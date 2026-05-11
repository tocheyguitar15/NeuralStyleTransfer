# Object-Oriented Programming Concepts Demonstration

# Classes and Objects
# Class blueprint of an object
# Object is an instance of a class 

# self - python, this - java

# class consists of attributes and methods

brand = "Generic" #variable
def func(): #function
    print("Function in global scope")


#4 properties of OOPs

from abc import ABC, abstractmethod

# ✅ CLASS
# A class is a blueprint for creating objects. It defines attributes and behaviors.
class Vehicle(ABC):
    # ✅ ACCESS SPECIFIERS
    # Public: accessible everywhere (default)
    # Protected: prefix with single underscore (_) — accessible within class and subclasses
    # Private: prefix with double underscore (__) — accessible only within the class

    def __init__(self, brand, speed):
        self.brand = brand              # public attribute
        self._speed = speed             # protected attribute
        self.__engine_status = False    # private attribute

    # ✅ ENCAPSULATION
    # Wrapping data and methods together, restricting direct access to some components
    def start_engine(self):
        self.__engine_status = True
        print(f"{self.brand} engine started.")

    def stop_engine(self):
        self.__engine_status = False
        print(f"{self.brand} engine stopped.")

    def get_engine_status(self):
        return "Running" if self.__engine_status else "Stopped"

    # ✅ ABSTRACTION
    # Hiding complex implementation and showing only essential features
    @abstractmethod
    def drive(self):
        pass


# ✅ INHERITANCE
# A class can inherit properties and methods from another class
class Car(Vehicle):
    def __init__(self, brand, speed, fuel_type):
        super().__init__(brand, speed)
        self.fuel_type = fuel_type

    # ✅ POLYMORPHISM: METHOD OVERRIDING
    # Same method name, different behavior in subclass
    def drive(self):
        print(f"{self.brand} car is driving at {self._speed} km/h using {self.fuel_type}.")


# ✅ MULTIPLE INHERITANCE
class MusicSystem:
    def play_music(self):
        print("Playing music...")

class LuxuryCar(Car, MusicSystem):
    def __init__(self, brand, speed, fuel_type, seat_material):
        super().__init__(brand, speed, fuel_type)
        self.seat_material = seat_material

    def drive(self):
        print(f"{self.brand} luxury car with {self.seat_material} seats is cruising at {self._speed} km/h.")


# ✅ POLYMORPHISM: METHOD OVERLOADING (simulated using default arguments)
class SpeedCalculator:
    def calculate_speed(self, distance, time=1):  # default value for time
        return distance / time


# ✅ CLASS METHOD and STATIC METHOD
class VehicleCounter:
    count = 0  # class variable

    @classmethod
    def increment(cls):
        cls.count += 1

    @staticmethod
    def is_speeding(speed, limit=80):
        return speed > limit


# ✅ OBJECT CREATION
# An object is an instance of a class. It holds actual data and can use class methods.

# Creating a Car object
car1 = Car("Toyota", 60, "Petrol")
car1.start_engine()
car1.drive()
print("Engine status:", car1.get_engine_status())

# Creating a LuxuryCar object
lux_car = LuxuryCar("BMW", 100, "Diesel", "leather")
lux_car.start_engine()
lux_car.drive()
lux_car.play_music()

# Using SpeedCalculator (method overloading simulation)
calc = SpeedCalculator()
print("Speed (default time):", calc.calculate_speed(100), "km/h")
print("Speed (custom time):", calc.calculate_speed(100, 2), "km/h")

# Using VehicleCounter
VehicleCounter.increment()
print("Total vehicles:", VehicleCounter.count)
print("Is speeding?", VehicleCounter.is_speeding(100))