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


class Vector2:
    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)
    
    # Addition
    def __add__(self, other):
        if isinstance(other, Vector2):
            return Vector2(self.x + other.x, self.y + other.y)
        elif isinstance(other, (int, float)):
            return Vector2(self.x + other, self.y + other)
        else:
            return NotImplemented
    
    def __radd__(self, other):
        return self.__add__(other)
    
    def __iadd__(self, other):
        if isinstance(other, Vector2):
            self.x += other.x
            self.y += other.y
        elif isinstance(other, (int, float)):
            self.x += other
            self.y += other
        else:
            return NotImplemented
        return self
    
    # Subtraction
    def __sub__(self, other):
        if isinstance(other, Vector2):
            return Vector2(self.x - other.x, self.y - other.y)
        elif isinstance(other, (int, float)):
            return Vector2(self.x - other, self.y - other)
        else:
            return NotImplemented
    
    def __rsub__(self, other):
        if isinstance(other, Vector2):
            return Vector2(other.x - self.x, other.y - self.y)
        elif isinstance(other, (int, float)):
            return Vector2(other - self.x, other - self.y)
        else:
            return NotImplemented
    
    def __isub__(self, other):
        if isinstance(other, Vector2):
            self.x -= other.x
            self.y -= other.y
        elif isinstance(other, (int, float)):
            self.x -= other
            self.y -= other
        else:
            return NotImplemented
        return self
    
    # Multiplication
    def __mul__(self, other):
        if isinstance(other, Vector2):
            # Element-wise multiplication
            return Vector2(self.x * other.x, self.y * other.y)
        elif isinstance(other, (int, float)):
            # Scalar multiplication
            return Vector2(self.x * other, self.y * other)
        else:
            return NotImplemented
    
    def __rmul__(self, other):
        return self.__mul__(other)
    
    def __imul__(self, other):
        if isinstance(other, Vector2):
            self.x *= other.x
            self.y *= other.y
        elif isinstance(other, (int, float)):
            self.x *= other
            self.y *= other
        else:
            return NotImplemented
        return self
    
    # Division
    def __truediv__(self, other):
        if isinstance(other, Vector2):
            if other.x == 0 or other.y == 0:
                raise ZeroDivisionError("Cannot divide by zero vector component")
            return Vector2(self.x / other.x, self.y / other.y)
        elif isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError("Cannot divide by zero")
            return Vector2(self.x / other, self.y / other)
        else:
            return NotImplemented
    
    def __rtruediv__(self, other):
        if isinstance(other, (int, float)):
            if self.x == 0 or self.y == 0:
                raise ZeroDivisionError("Cannot divide by zero vector component")
            return Vector2(other / self.x, other / self.y)
        else:
            return NotImplemented
    
    def __itruediv__(self, other):
        if isinstance(other, Vector2):
            if other.x == 0 or other.y == 0:
                raise ZeroDivisionError("Cannot divide by zero vector component")
            self.x /= other.x
            self.y /= other.y
        elif isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError("Cannot divide by zero")
            self.x /= other
            self.y /= other
        else:
            return NotImplemented
        return self
    
    # Floor division
    def __floordiv__(self, other):
        if isinstance(other, Vector2):
            if other.x == 0 or other.y == 0:
                raise ZeroDivisionError("Cannot divide by zero vector component")
            return Vector2(self.x // other.x, self.y // other.y)
        elif isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError("Cannot divide by zero")
            return Vector2(self.x // other, self.y // other)
        else:
            return NotImplemented
    
    def __ifloordiv__(self, other):
        if isinstance(other, Vector2):
            if other.x == 0 or other.y == 0:
                raise ZeroDivisionError("Cannot divide by zero vector component")
            self.x //= other.x
            self.y //= other.y
        elif isinstance(other, (int, float)):
            if other == 0:
                raise ZeroDivisionError("Cannot divide by zero")
            self.x //= other
            self.y //= other
        else:
            return NotImplemented
        return self
    
    # Unary operators
    def __neg__(self):
        return Vector2(-self.x, -self.y)
    
    def __pos__(self):
        return Vector2(self.x, self.y)
    
    def __abs__(self):
        return Vector2(abs(self.x), abs(self.y))
    
    # Comparison operators
    def __eq__(self, other):
        if isinstance(other, Vector2):
            return self.x == other.x and self.y == other.y
        return False
    
    def __ne__(self, other):
        return not self.__eq__(other)
    
    def __lt__(self, other):
        if isinstance(other, Vector2):
            return self.magnitude() < other.magnitude()
        elif isinstance(other, (int, float)):
            return self.magnitude() < other
        else:
            return NotImplemented
    
    def __le__(self, other):
        if isinstance(other, Vector2):
            return self.magnitude() <= other.magnitude()
        elif isinstance(other, (int, float)):
            return self.magnitude() <= other
        else:
            return NotImplemented
    
    def __gt__(self, other):
        if isinstance(other, Vector2):
            return self.magnitude() > other.magnitude()
        elif isinstance(other, (int, float)):
            return self.magnitude() > other
        else:
            return NotImplemented
    
    def __ge__(self, other):
        if isinstance(other, Vector2):
            return self.magnitude() >= other.magnitude()
        elif isinstance(other, (int, float)):
            return self.magnitude() >= other
        else:
            return NotImplemented
    
    # String representation
    def __str__(self):
        return f"Vector2({self.x}, {self.y})"
    
    def __repr__(self):
        return f"Vector2({self.x}, {self.y})"
    
    # Indexing support
    def __getitem__(self, index):
        if index == 0:
            return self.x
        elif index == 1:
            return self.y
        else:
            raise IndexError("Vector2 index out of range (0-1)")
    
    def __setitem__(self, index, value):
        if index == 0:
            self.x = float(value)
        elif index == 1:
            self.y = float(value)
        else:
            raise IndexError("Vector2 index out of range (0-1)")
    
    # Length and iteration support
    def __len__(self):
        return 2
    
    def __iter__(self):
        yield self.x
        yield self.y
    
    # Hash support for use in sets and as dict keys
    def __hash__(self):
        return hash((self.x, self.y))
    
    # Vector-specific methods
    def magnitude(self):
        """Returns the magnitude (length) of the vector"""
        return (self.x ** 2 + self.y ** 2) ** 0.5
    
    def magnitude_squared(self):
        """Returns the squared magnitude of the vector (faster than magnitude)"""
        return self.x ** 2 + self.y ** 2
    
    def normalized(self):
        """Returns a normalized copy of the vector"""
        mag = self.magnitude()
        if mag == 0:
            return Vector2(0, 0)
        return Vector2(self.x / mag, self.y / mag)
    
    def normalize(self):
        """Normalizes the vector in place"""
        mag = self.magnitude()
        if mag != 0:
            self.x /= mag
            self.y /= mag
        return self
    
    def dot(self, other):
        """Returns the dot product with another vector"""
        if isinstance(other, Vector2):
            return self.x * other.x + self.y * other.y
        else:
            raise TypeError("Dot product requires another Vector2")
    
    def cross(self, other):
        """Returns the 2D cross product (scalar) with another vector"""
        if isinstance(other, Vector2):
            return self.x * other.y - self.y * other.x
        else:
            raise TypeError("Cross product requires another Vector2")
    
    def distance_to(self, other):
        """Returns the distance to another vector"""
        if isinstance(other, Vector2):
            return (other - self).magnitude()
        else:
            raise TypeError("Distance calculation requires another Vector2")
    
    def distance_squared_to(self, other):
        """Returns the squared distance to another vector (faster than distance_to)"""
        if isinstance(other, Vector2):
            return (other - self).magnitude_squared()
        else:
            raise TypeError("Distance calculation requires another Vector2")
    
    def angle_to(self, other):
        """Returns the angle (in radians) to another vector"""
        import math
        if isinstance(other, Vector2):
            dot_product = self.dot(other)
            mag_product = self.magnitude() * other.magnitude()
            if mag_product == 0:
                return 0
            return math.acos(max(-1, min(1, dot_product / mag_product)))
        else:
            raise TypeError("Angle calculation requires another Vector2")
    
    def rotate(self, angle_radians):
        """Rotates the vector by the given angle (in radians) and returns a new vector"""
        import math
        cos_a = math.cos(angle_radians)
        sin_a = math.sin(angle_radians)
        return Vector2(
            self.x * cos_a - self.y * sin_a,
            self.x * sin_a + self.y * cos_a
        )
    
    def lerp(self, other, t):
        if isinstance(other, Vector2):
            return Vector2(
                self.x + (other.x - self.x) * t,
                self.y + (other.y - self.y) * t
            )
        else:
            raise TypeError("Lerp requires another Vector2")
    
    def copy(self):
        return Vector2(self.x, self.y)
    

