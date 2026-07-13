from pydantic import BaseModel

class Cliente(BaseModel):
    nome: str
    email: str
    telefone: str

    def exibir_informacoes(self):
        print(f"Nome: {self.nome}")
        print(f"E-mail: {self.email}")
        print(f"Telefone: {self.telefone}")