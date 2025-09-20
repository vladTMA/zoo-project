import json
import pandas as pd
from typing import Optional, List

# Создаем класс сотрудников зоопарка
class Employee:
    def __init__(self, emp_id: int, emp_name: str, emp_age: int, role: str):
        self.emp_id = emp_id
        self.emp_name = emp_name
        self.emp_age = emp_age
        self.role = role
        self.assigned_animals: List[int] = [] # Список id животных

        # Создаем для класса сотрудников метод
    def work_as(self):
        print(f"{self.emp_name} работает {self.role}")

    # Создаем словарь - сохранение и вызов
    def to_dict(self):
        return {
            'id': self.emp_id,
            "name": self.emp_name,
            'age': self.emp_age,
            "role": self.role
        }

    @staticmethod
    def from_dict(data):
        return Employee(data["id"], data["name"], data["age"], data["role"])

# Создаем класс Animal (животные)
class Animal:
    def __init__(self, animal_id: int, name: str, age: int):
        self.animal_id = animal_id
        self.name = name
        self.age = age
        self.caretaker: Optional[Employee] = None  # композиция
        self.caretaker_id: Optional[int] = None # id сотрудника

    def to_dict(self):
        return {
            "id": self.animal_id,
            "name": self.name,
            "age": self.age,
            "type": self.__class__.__name__,
            "extra": self._extra_attributes(),
            "caretaker_id": self.caretaker_id
        }

    @staticmethod
    def from_dict(data):
        animal_id = data["id"]
        name = data["name"]
        age = data["age"]
        type_ = data["type"]
        extra = data.get("extra", {})  # безопасно, если ключа нет

        if type_ == "Mammal":
            animal = Mammal(animal_id, name, age, extra.get("fur_type", ""))
        elif type_ == "Bird":
            animal = Bird(animal_id, name, age, extra.get("can_fly", False))
        elif type_ == "Reptile":
            animal = Reptile(animal_id, name, age, extra.get("is_venomous", False))
        else:
            animal = Animal(animal_id, name, age)

        # Восстановление caretaker_id
        animal.caretaker_id = data.get("caretaker_id")
        return animal

    def _extra_attributes(self):
        return {}

    def assign_caretaker(self, employee: Employee):
        self.caretaker = employee

    # Создаем для класса Animal методы
    def eat(self):
        print(f"{self.name} питается.")

    def make_sound(self):
        print(f"{self.name} издает звуки.")

# Создаем подклассы
class Mammal(Animal):
    def __init__(self, animal_id: int, name: str, age: int, fur_type: str):
        super().__init__(animal_id, name, age)
        self.fur_type = fur_type

    def make_sound(self):
        print(f"{self.name} рычит.")

    def _extra_attributes(self):
        return {"fur_type": self.fur_type}

class Bird(Animal):
    def __init__(self, animal_id: int,  name: str, age: int, can_fly: bool):
        super().__init__(animal_id, name, age)
        self.can_fly = can_fly

    def make_sound(self):
        print(f"{self.name} поет.")

    def _extra_attributes(self):
        return {"can_fly": self.can_fly}

class Reptile(Animal):
    def __init__(self, animal_id: int, name: str, age: int, is_venomous: bool):
        super().__init__(animal_id, name, age)
        self.is_venomous = is_venomous

    def make_sound(self):
        print(f"{self.name} шипит.")

    def _extra_attributes(self):
        return {"is_venomous": self.is_venomous}

def animal_make_sound(animal: Animal):
    animal.make_sound()

# Создаем класс Zoo (Зоопарк)
class Zoo:
    def __init__(self, director: Employee):
        self.__director = director # приватный атрибут
        self.animals = []
        self.employees = [director] # директор сразу добавляется

    def __is_director(self, employee: Employee) -> bool:
        return employee.emp_name == self.__director.emp_name and employee.role == "директор"

    def add_employee(self, actor: Employee, new_employee: Employee):
        if self.__is_director(actor):
            self.employees.append(new_employee)
            print(f"Добавлен новый сотрудник: {new_employee.emp_name}")
        else:
            print(f"{actor.emp_name} не имеет права добавлять сотрудника")

    def add_animal(self, animal: Animal):
        self.animals.append(animal)
        print(f"Добавлено животное: {animal.name}")

    def show_all(self):
        print("\nЖивотные в зоопарке:")
        for animal in self.animals:
            print(f"- {animal.name}, возраст: {animal.age}")

        print("\nРаботники зоопарка:")
        for emp in self.employees:
            print(f"- {emp.emp_name}, роль: {emp.role}")

    def export_data(self, filename: str, f_format: str = "json"):
        if f_format == "json":
            data = {
                "director": self.__director.to_dict(),
                "employees": [e.to_dict() for e in self.employees],
                "animals": [a.to_dict() for a in self.animals]
            }
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            print(f"Состояние зоопарка сохранено в JSON: {filename}")
        elif f_format == "txt":
            with open(filename, "w", encoding="utf-8") as f:
                f.write("Животные в зоопарке:\n")
                for animal in self.animals:
                    f.write(f"- {animal.name}, возраст: {animal.age}, тип: {animal.__class__.__name__}\n")
                f.write("\nСотрудники зоопарка:\n")
                for emp in self.employees:
                    f.write(f"- {emp.emp_name}, возраст: {emp.emp_age}, роль: {emp.role}\n")
            print(f"Отчёт сохранён в TXT: {filename}")
        else:
            print(f"Формат '{f_format}' не поддерживается. Используйте 'json' или 'txt'.")

    def export_animals_by_type(self):
        types = ["Mammal", "Bird", "Reptile"]
        for t in types:
            filtered = [a for a in self.animals if a.__class__.__name__ == t]
            df = pd.DataFrame([{
                "ID": a.animal_id,
                "Имя": a.name,
                "Возраст": a.age,
                "Опекун ID": a.caretaker_id
            } for a in filtered])

            filename = f"{t.lower()}s.xlsx"
            writer = pd.ExcelWriter(filename, engine="xlsxwriter")
            df.to_excel(writer, sheet_name=t, index=False)

            workbook = writer.book
            worksheet = writer.sheets[t]
            format_red = workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006'})
            worksheet.conditional_format('C2:C100', {
                'type': 'cell',
                'criteria': '>',
                'value': 5,
                'format': format_red
            })

            writer.close()
            print(f"Экспортировано: {filename}")

    def export_employees_by_role(self):
        roles = set(e.role for e in self.employees)
        for role in roles:
            filtered = [e for e in self.employees if e.role == role]
            df = pd.DataFrame([{
                "ID": e.emp_id,
                "Имя": e.emp_name,
                "Возраст": e.emp_age,
                "Животные под опекой": ", ".join(map(str, e.assigned_animals))
            } for e in filtered])

            filename = f"{role.lower()}s.xlsx"
            writer = pd.ExcelWriter(filename, engine="xlsxwriter")
            df.to_excel(writer, sheet_name=role, index=False)

            workbook = writer.book
            worksheet = writer.sheets[role]
            format_yellow = workbook.add_format({'bg_color': '#FFEB9C', 'font_color': '#9C6500'})
            worksheet.conditional_format('C2:C100', {
                'type': 'cell',
                'criteria': '<',
                'value': 25,
                'format': format_yellow
            })

            writer.close()
            print(f"Экспортировано: {filename}")

    def assign_animal_to_employee(self, actor: Employee, animal_id: int, employee_id: int):
        if not self.__is_director(actor):
            print(f"{actor.emp_name} не имеет прав назначать животных.")
            return

        animal = next((a for a in self.animals if a.animal_id == animal_id), None)
        employee = next((e for e in self.employees if e.emp_id == employee_id), None)

        if animal and employee:
            animal.caretaker_id = employee.emp_id
            animal.assign_caretaker(employee)
            employee.assigned_animals.append(animal.animal_id)
            print(f"{animal.name} назначен под опеку {employee.emp_name}")
        else:
            print("Животное или сотрудник не найдены")

    @staticmethod
    def load_from_file(filename: str):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)

            director = Employee.from_dict(data["director"])
            zoo = Zoo(director)

            for emp_data in data["employees"]:
                emp = Employee.from_dict(emp_data)
                zoo.employees.append(emp)

            for animal_data in data["animals"]:
                animal = Animal.from_dict(animal_data)
                zoo.animals.append(animal)
                if animal.caretaker_id:
                    for emp in zoo.employees:
                        if emp.emp_id == animal.caretaker_id:
                            animal.assign_caretaker(emp)
                            emp.assigned_animals.append(animal.animal_id)
                            break

            print(f"Зоопарк загружен из {filename}")
            return zoo
        except FileNotFoundError:
            print(f"Файл {filename} не найден")
            return None
        except json.JSONDecodeError:
            print(f"Ошибка декодирования JSON в файле {filename}")
            return None

# Создаем представителей класса животных
def create_animals():
    # Млекопитающие (Mammal) с разной окраской меха
    mammal1 = Mammal(101,"Бурый медведь", 6,"бурый")
    mammal2 = Mammal(102, "Белый медведь", 4, "белый")
    mammal3 = Mammal(103,"Лиса", 3, "рыжий")
    mammal4 = Mammal(104,"Зебра", 5, "полосатая")

   # Птицы поют или не поют
    bird1 = Bird(201,"Соловей", 2, True)
    bird2 = Bird(202,"Попугай", 3, False)
    bird3 = Bird(203,"Иволга", 1, True)
    bird4 = Bird(204,"Страус", 4, False)

    # Рептилии
    reptile1 = Reptile(301,"Черепаха", 5, False)
    reptile2 = Reptile(302,"Кобра", 1, True)
    reptile3 = Reptile(303, "Эфа", 1, True)
    reptile4 = Reptile(304,"Полоз", 1, False)

    # Создаем зоопарк
    director = Employee(1,"Сергей", 30, "директор")
    zoo = Zoo(director)

    # Добавляем животных
    for animal in [mammal1, mammal2, mammal3, mammal4, bird1, bird2, bird3, bird4, reptile1, reptile2, reptile3, reptile4]:
        zoo.add_animal(animal)

    # Добавляем сотрудников от имени директора
    zoo.add_employee(director, Employee(2, "Инга", 21, "бухгалтер"))
    zoo.add_employee(director, Employee(3, "Анна", 26, "ветеринар"))
    zoo.add_employee(director, Employee(4, "Анна", 30, "ветеринар"))
    zoo.add_employee(director, Employee(5,"Игорь", 45, "смотритель"))
    zoo.add_employee(director, Employee(6, "Элеонора", 27, "смотритель"))
    zoo.add_employee(director, Employee(7, "Злата", 22, "смотритель"))
    zoo.add_employee(director, Employee(8, "Олег", 20, "смотритель"))
    zoo.add_employee(director, Employee(9,"Иван", 30, "охранник"))

    # Назначаем животных сотрудникам
    zoo.assign_animal_to_employee(director, 101, 5)  # Бурый медведь -> Игорь
    zoo.assign_animal_to_employee(director, 201, 6)  # Соловей -> Элеонора

    # Показываем всех
    zoo.show_all()
    zoo.export_data("zoo_report.txt", f_format="txt")

    # Экспорт в Excel
    zoo.export_animals_by_type()
    zoo.export_employees_by_role()

    # Тестируем сохранение и загрузку
    zoo.export_data("zoo_data.json")
    loaded_zoo = Zoo.load_from_file("zoo_data.json")
    loaded_zoo.show_all()

    # Тестируем звуки
    for animal in [mammal1, bird1, reptile1]:
        animal_make_sound(animal)

# Вызов функции
create_animals()















