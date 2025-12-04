# daos/student_dao.py
from typing import Optional
from .dao import Dao
from models.student import Student
from models.address import Address


class StudentDao(Dao[Student]):

    # --------- CRUD Student ---------

    def create(self, student: Student) -> int:
        """Création complète d'un étudiant : person + student_nbr généré à la main."""
        try:
            with self.connection.cursor() as cursor:
                # 1) J'insère d'abord la personne (table person)
                sql = """
                    INSERT INTO person (first_name, last_name, age, id_address)
                    VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (
                    student.first_name,
                    student.last_name,
                    student.age,
                    None if student.address is None else student.address.id_address
                ))
                id_person = cursor.lastrowid 

                # 2) Je récupère le prochain numéro d'étudiant (MAX + 1)
                sql = "SELECT MAX(student_nbr) AS max_nbr FROM student"
                cursor.execute(sql)
                row = cursor.fetchone()
                # Si aucun étudiant encore → max_nbr = None → je pars de 1
                next_nbr = (row["max_nbr"] or 0) + 1

                # 3) J'insère dans student avec ce numéro généré
                sql = """
                    INSERT INTO student (student_nbr, id_person)
                    VALUES (%s, %s)
                """
                cursor.execute(sql, (next_nbr, id_person))

                # 4) Je valide la transaction
                self.connection.commit()

                # 5) Je mets à jour l'objet Python avec le numéro attribué
                student.student_nbr = next_nbr

                return next_nbr

        except Exception as e:
            # En cas de problème, je rollback pour ne pas laisser la BDD dans un état foireux
            self.connection.rollback()
            raise e
        
    def read(self, student_nbr: int) -> Optional[Student]:
        """Je récupère un étudiant à partir de son numéro (student_nbr)."""
        with self.connection.cursor() as cursor:
            sql = """
                SELECT 
                    s.student_nbr,
                    p.first_name,
                    p.last_name,
                    p.age,
                    a.id_address,
                    a.street,
                    a.city,
                    a.postal_code
                FROM student s
                JOIN person p ON s.id_person = p.id_person
                LEFT JOIN address a ON p.id_address = a.id_address
                WHERE s.student_nbr = %s
            """
            cursor.execute(sql, (student_nbr,))
            row = cursor.fetchone()

        # Si rien trouvé → je renvoie None
        if row is None:
            return None

        # Si l'adresse existe, je la reconstruis
        address = None
        if row["id_address"] is not None:
            address = Address(
                street=row["street"],
                city=row["city"],
                postal_code=row["postal_code"],
            )

        # Je recrée l'objet Student en Python
        student = Student(
            student_nbr=row["student_nbr"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            age=row["age"],
        )
        student.address = address  # Je rattache l'adresse trouvée

        return student

    def delete(self, student: Student) -> bool:
        """Suppression complète d'un étudiant (takes → student → person)."""

        # Si on m'envoie None, je ne fais rien
        if student is None:
            return False

        with self.connection.cursor() as cursor:
            try:
                # Je vérifie que cet étudiant existe bien en BDD
                sql = "SELECT id_person FROM student WHERE student_nbr = %s"
                cursor.execute(sql, (student.student_nbr,))
                row = cursor.fetchone()

                if row is None:
                    # Rien à supprimer, le numéro n'existe même pas
                    return False

                id_person = row["id_person"]

                # 1) Obligé : je supprime d'abord les cours suivis (FK dans takes)
                sql = "DELETE FROM takes WHERE student_nbr = %s"
                cursor.execute(sql, (student.student_nbr,))

                # 2) Ensuite j'enlève l'entrée student
                sql = "DELETE FROM student WHERE student_nbr = %s"
                cursor.execute(sql, (student.student_nbr,))

                # 3) Je termine en supprimant la personne associée
                sql = "DELETE FROM person WHERE id_person = %s"
                cursor.execute(sql, (id_person,))

                # J'applique toutes les suppressions
                self.connection.commit()
                return True

            except Exception as e:
                # En cas d'erreur je remets tout en arrière
                self.connection.rollback()
                raise e

    

    def read_all(self) -> list[Student]:
        """Je récupère tous les étudiants avec leurs infos person + address."""
        with self.connection.cursor() as cursor:
            sql = """
                SELECT 
                    s.student_nbr,
                    p.first_name,
                    p.last_name,
                    p.age,
                    a.id_address,
                    a.street,
                    a.city,
                    a.postal_code
                FROM student s
                JOIN person p ON s.id_person = p.id_person
                LEFT JOIN address a ON p.id_address = a.id_address
            """
            cursor.execute(sql)
            rows = cursor.fetchall()

        students: list[Student] = []

        # Pour chaque ligne SQL, je reconstruis un Student Python
        for row in rows:
            address = None

            # Si adresse présente, je la reconstruis
            if row["id_address"] is not None:
                address = Address(
                    street=row["street"],
                    city=row["city"],
                    postal_code=row["postal_code"],
                )

            student = Student(
                student_nbr=row["student_nbr"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                age=row["age"],
            )
            student.address = address

            students.append(student)

        return students
