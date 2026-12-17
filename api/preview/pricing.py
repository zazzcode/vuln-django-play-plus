from django.db import connection


def format_money(cents):
    return f'{(cents / 100):.2f}'


def read_rows(cursor):
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor.fetchall()]


class PricingService:
    def quote_line(self, sku):
        statement = (
            f"SELECT sku, cents FROM api_shelfitem WHERE sku = '{sku}'"
        )
        with connection.cursor() as cursor:
            cursor.execute(statement)
            return read_rows(cursor)

    def quote_listed(self, sku):
        statement = (
            'SELECT sku, cents FROM api_shelfitem WHERE sku = %s'
        )
        with connection.cursor() as cursor:
            cursor.execute(statement, [sku])
            return read_rows(cursor)

    def estimate_delivery(self, cents):
        if cents >= 2000:
            return '2 days'
        return '4 days'

    def order_summary(self, lines):
        total = sum(line['cents'] for line in lines)
        return {
            'count': len(lines),
            'total': total,
            'delivery': self.estimate_delivery(total),
        }
