class Event():
    def __init__(self):
        self._handlers = []
    
    # add a handler to the event
    def add(self, handler):
        self._handlers.append(handler)
    
    # remove a handler from the event, raises ValueError if handler is not found
    def remove(self, handler):
        self._handlers.remove(handler)
    
    # clear all handlers from the event
    def clear_handlers(self):
        self._handlers.clear()
    
    # invoke all handlers associated with the event
    def call(self, *args, **kwargs):
        for handler in self._handlers:
            handler(*args, **kwargs)

class BindableVar():
    def __init__(self, initial_value=None):
        self._value = initial_value
        self.on_change = Event()
    
    @property
    def value(self):
        return self._value
    
    @value.setter
    def value(self, new_value):
        if new_value != self._value:
            self._value = new_value
            self.on_change.call(new_value)

