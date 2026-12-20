class WebhookLimitReached(Exception):
    def __init__(self):
        super().__init__(
            "This channel has reached the maximum webhook limit (15). "
            "Please remove an unused webhook and try again."
        )