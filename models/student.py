# models/student.py
# -*- coding: utf-8 -*-

"""
Classe Student, fille de la classe Person
"""

from dataclasses import dataclass, field
from .person import Person
from .course import Course


@dataclass
class Student(Person):
    """Elève suivant un ou plusieurs cours de l'école."""
    student_nbr: int                     
    courses_taken: list[Course] = field(default_factory=list, init=False)

    def add_course(self, course: Course) -> None:
        """Ajout du cours course à la liste des cours suivis par l'élève."""
        self.courses_taken.append(course)
        course.students_taking_it.append(self)

    def __str__(self) -> str:
        person_str = super().__str__()
        return f"{person_str}, n° étudiant : {self.student_nbr}"
