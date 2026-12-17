class OrderPreview:
    def __init__(self, pricing):
        self.pricing = pricing

    def summary(self, lines):
        return self.pricing.order_summary(lines)
