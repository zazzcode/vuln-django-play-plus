from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models, router


class Workspace(models.Model):
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class DemoIdentity(models.Model):
    name = models.CharField(max_length=32, primary_key=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.CASCADE,
        related_name='+',
    )
    workspace = models.OneToOneField(
        Workspace, null=True, on_delete=models.CASCADE, related_name='+',
    )

    class Meta:
        default_permissions = ()


class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = 'owner', 'Owner'
        EDITOR = 'editor', 'Editor'
        VOTER = 'voter', 'Voter'

    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    role = models.CharField(max_length=6, choices=Role.choices)
    note = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['workspace', 'user'], name='membership_workspace_user',
            ),
        ]

    def __str__(self):
        return f'{self.user} in {self.workspace}'


class Survey(models.Model):
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    title = models.CharField(max_length=150)
    details = models.TextField(blank=True)
    is_draft = models.BooleanField(default=False)
    opens_at = models.DateTimeField()
    closed_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    settings = models.JSONField(default=dict, blank=True)
    passcode = models.CharField(max_length=128, blank=True)

    def __str__(self):
        return self.title


class Option(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE)
    text = models.CharField(max_length=150)
    votes = models.PositiveIntegerField(default=0)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['position', 'pk']

    def __str__(self):
        return self.text

    def clean(self):
        super().clean()
        self._validate_survey(router.db_for_write(type(self), instance=self))

    def save(self, *, force_insert=False, force_update=False, using=None,
             update_fields=None):
        using = using or router.db_for_write(type(self), instance=self)
        if not update_fields or {'survey', 'survey_id'} & set(update_fields):
            self._validate_survey(using)
        super().save(
            force_insert=force_insert, force_update=force_update, using=using,
            update_fields=update_fields,
        )

    def _validate_survey(self, using):
        if self.pk is not None and self.ballot_set.using(using).exclude(
            survey_id=self.survey_id,
        ).exists():
            raise ValidationError({'survey': 'This option has ballots.'})


class Ballot(models.Model):
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE)
    option = models.ForeignKey(Option, on_delete=models.CASCADE)
    voter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
    )
    note = models.TextField(blank=True)
    cast_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['survey', 'voter'], name='ballot_survey_voter',
            ),
        ]

    def __str__(self):
        return f'{self.voter} on {self.survey}'

    def clean(self):
        super().clean()
        self._validate_option(router.db_for_write(type(self), instance=self))

    def save(self, *, force_insert=False, force_update=False, using=None,
             update_fields=None):
        using = using or router.db_for_write(type(self), instance=self)
        if update_fields is None:
            self._validate_option(using)
        super().save(
            force_insert=force_insert, force_update=force_update, using=using,
            update_fields=update_fields,
        )

    def _validate_option(self, using):
        if self.option_id is not None and Option.objects.using(using).filter(
            pk=self.option_id,
        ).exclude(survey_id=self.survey_id).exists():
            raise ValidationError(
                {'option': 'Choose an option from this survey.'},
            )
