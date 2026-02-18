# Repositories: capa de acceso a datos (opcional, usar cuando services crezcan)
# Ejemplo de uso:
#
# class UserRepository:
#     def __init__(self, db: Session):
#         self.db = db
#
#     def find_by_email(self, email: str) -> Optional[User]:
#         return self.db.query(User).filter(User.email == email).first()
#
#     def find_active_users(self) -> List[User]:
#         return self.db.query(User).filter(User.is_active == True).all()
