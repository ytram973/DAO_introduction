# -*- coding: utf-8 -*-

from typing import Optional
from .dao import Dao
from models.teacher import Teacher
from models.address import Address


class TeacherDao(Dao[Teacher]):

    # Méthode de création d'un enseignant (insertion dans person + teacher)
    def create(self, teacher: Teacher) -> int:
        try:
            with self.connection.cursor() as cursor:

                # J'insère d'abord dans la table person
                sql = """
                    INSERT INTO person (first_name, last_name, age, id_address)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    teacher.first_name,
                    teacher.last_name,
                    teacher.age,
                    None if teacher.address is None else teacher.address.id_address
                ))
                id_person = cursor.lastrowid  

                # Maintenant j'insère le teacher en liant avec id_person
                sql = """
                    INSERT INTO teacher (id_person, hiring_date)
                    VALUES (%s, %s)
                """
                cursor.execute(sql, (id_person, teacher.hiring_date))

                self.connection.commit()  # Je valide les deux insertions

                # Je récupère l'id du professeur et je le synchronise avec l'objet Python
                id_teacher = cursor.lastrowid
                teacher.id = id_teacher

                return id_teacher

        except Exception as e:
            # En cas d’erreur, je rollback pour éviter un état incohérent
            self.connection.rollback()
            raise e

    # Lecture d'un enseignant à partir de son id_teacher
    def read(self, id_teacher: int) -> Optional[Teacher]:
        with self.connection.cursor() as cursor:
            sql = """
                SELECT 
                    t.id_teacher,
                    t.hiring_date,
                    p.first_name,
                    p.last_name,
                    p.age,
                    a.id_address,
                    a.street,
                    a.city,
                    a.postal_code
                FROM teacher t
                JOIN person p ON t.id_person = p.id_person
                LEFT JOIN address a ON p.id_address = a.id_address
                WHERE t.id_teacher = %s
            """
            cursor.execute(sql, (id_teacher,))
            row = cursor.fetchone()

        # Si rien trouvé → je renvoie None
        if row is None:
            return None

        # Je construis l'adresse seulement si elle existe
        address = None
        if row["id_address"] is not None:
            address = Address(
                street=row["street"],
                city=row["city"],
                postal_code=row["postal_code"],
            )

        # Création de l'objet Teacher avec les infos BDD
        teacher = Teacher(
            first_name=row["first_name"],
            last_name=row["last_name"],
            age=row["age"],
            hiring_date=row["hiring_date"],
        )
        teacher.id = row["id_teacher"]      # Je remets l'id trouvé
        teacher.address = address           # J'attache l'adresse éventuelle

        return teacher

    # Mise à jour d'un enseignant (pour l'instant : hiring_date uniquement)
    def update(self, teacher: Teacher) -> bool:
        with self.connection.cursor() as cursor:
            try:
                # Je mets à jour uniquement la table teacher pour le moment
                sql = """
                    UPDATE teacher 
                    SET hiring_date = %s
                    WHERE id_teacher = %s
                """
                cursor.execute(sql, (teacher.hiring_date, teacher.id))

                self.connection.commit()
                return True

            except Exception as e:
                self.connection.rollback()
                raise e

    # Suppression d’un enseignant (professionnel + person)
    def delete(self, teacher: Teacher) -> bool:
        with self.connection.cursor() as cursor:
            try:
                # Je récupère d'abord id_person lié au teacher
                sql = "SELECT id_person FROM teacher WHERE id_teacher = %s"
                cursor.execute(sql, (teacher.id,))
                row = cursor.fetchone()
                if row is None:
                    return False  # Aucun prof avec cet id

                id_person = row["id_person"]

                # Je supprime le teacher
                sql = "DELETE FROM teacher WHERE id_teacher = %s"
                cursor.execute(sql, (teacher.id,))

                # Je supprime ensuite la personne associée
                sql = "DELETE FROM person WHERE id_person = %s"
                cursor.execute(sql, (id_person,))

                self.connection.commit()  # Je valide les deux suppressions
                return True

            except Exception as e:
                self.connection.rollback()
                raise e

    # Chargement de tous les enseignants (utilisé au lancement de l'app)
    def read_all(self) -> list[Teacher]:
        with self.connection.cursor() as cursor:
            sql = """
                SELECT 
                    t.id_teacher,
                    t.hiring_date,
                    p.first_name,
                    p.last_name,
                    p.age,
                    a.id_address,
                    a.street,
                    a.city,
                    a.postal_code
                FROM teacher t
                JOIN person p ON t.id_person = p.id_person
                LEFT JOIN address a ON p.id_address = a.id_address
            """
            cursor.execute(sql)
            rows = cursor.fetchall()

        teachers: list[Teacher] = []

        # Je convertis chaque ligne SQL en objet Teacher Python
        for row in rows:
            address = None
            if row["id_address"] is not None:
                address = Address(
                    street=row["street"],
                    city=row["city"],
                    postal_code=row["postal_code"],
                )

            teacher = Teacher(
                first_name=row["first_name"],
                last_name=row["last_name"],
                age=row["age"],
                hiring_date=row["hiring_date"],
            )
            teacher.id = row["id_teacher"]
            teacher.address = address

            teachers.append(teacher)

        return teachers
