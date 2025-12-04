#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Application de gestion d'une école.
Point d'entrée : affichage des étudiants, exemples de CRUD via les DAO.
"""

from datetime import date

from daos.student_dao import StudentDao
from daos.teacher_dao import TeacherDao

from models.student import Student
from models.teacher import Teacher


def main() -> None:
    """Programme principal."""
    print("""\
--------------------------
Bienvenue dans notre école
--------------------------""")

    # ====== DAO ======
    student_dao = StudentDao()
    teacher_dao = TeacherDao()

    # ====== LISTE DES ÉTUDIANTS AU DÉMARRAGE ======
    print("Étudiants présents en base au démarrage :")
    students = student_dao.read_all()
    for s in students:
        print("  ", s)

    # ====== EXEMPLE : SUPPRESSION D'UN ÉTUDIANT ======
    # Ici je supprime l'étudiant avec le numéro 0 (à adapter selon ta BDD)
    # student_to_delete = student_dao.read(6)

    # if student_to_delete is None:
    #     print("\nAucun étudiant avec le numéro 0 à supprimer.")
    # else:
    #     ok = student_dao.delete(student_to_delete)
    #     print(f"\nSuppression de l'étudiant n°{student_to_delete.student_nbr} OK ? {ok}")

    # ====== EXEMPLE : CRÉATION D'UN NOUVEL ÉTUDIANT ======
    # new_student = Student(
    #     first_name="Marie",
    #     last_name="Curie",
    #     age=25,
    #     student_nbr=0
    # )
    # student_dao.create(new_student)
    # print("\nNouvel étudiant créé avec le numéro :", new_student.student_nbr)

    # ====== EXEMPLE : CRÉATION D'UN NOUVEL ENSEIGNANT ======
    # new_teacher = Teacher(
    #     first_name="Jean",
    #     last_name="Martin",
    #     age=29,
    #     hiring_date=date(2024, 1, 15)
    # )
    # teacher_dao.create(new_teacher)
    # print("Nouvel enseignant créé avec l'id :", new_teacher.id)

    # ====== EXEMPLE : MISE À JOUR D'UN ENSEIGNANT ======
    # teachers_a_up = teacher_dao.read(1)  # ex : id_teacher = 1
    # if teachers_a_up is not None:
    #     teachers_a_up.hiring_date = date(2025, 5, 20)
    #     teacher_dao.update(teachers_a_up)
    #     print("Enseignant mis à jour :", teacher_dao.read(1))

    # ====== LISTE FINALE DES ÉTUDIANTS ======
    print("\nÉtudiants en base après les opérations :")
    students_after = student_dao.read_all()
    for s in students_after:
        print("  ", s)


if __name__ == '__main__':
    main()
