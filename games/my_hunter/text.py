class AnimatedText:
    def __init__(self, text):
        self.text = text
        self.started = False
        self.start_time = 0.0
        self.finish_time = 0.0
        self.displayed_length = 0

    def update(self, elapsed_time):
        if not self.started:
            return False
        if elapsed_time < self.finish_time:
            duration = self.finish_time - self.start_time
            progress = (elapsed_time - self.start_time) / duration
            self.displayed_length = int(progress * len(self.text))
        else:
            self.displayed_length = len(self.text)
        return elapsed_time >= self.finish_time

    def get_displayed(self):
        return self.text[:self.displayed_length] if self.started else None
