import csv
import os
import datetime
from enum import Enum
import uuid

# --- Definições de Enums e Classes Básicas ---

class StatusTarefa(Enum):
    PENDENTE = "Pendente"
    EM_ANDAMENTO = "Em Andamento"
    CONCLUIDA = "Concluída"

class TipoTarefa(Enum):
    PROVA = "Prova"
    TRABALHO = "Trabalho"
    ATIVIDADE = "Atividade"
    AULA = "Aula"

class Tarefa:
    """
    Classe que representa uma tarefa acadêmica.
    """
    def __init__(self, titulo, descricao, data_entrega, disciplina_id, tipo, peso=1.0, status=StatusTarefa.PENDENTE, nota=None, id_tarefa=None):
        self.id = id_tarefa if id_tarefa else str(uuid.uuid4())[:8] # Gera ID curto se não fornecido
        self.titulo = titulo
        self.descricao = descricao
        self.data_entrega = data_entrega # Espera string 'YYYY-MM-DD' ou objeto date
        self.disciplina_id = disciplina_id
        self.tipo = tipo if isinstance(tipo, TipoTarefa) else TipoTarefa(tipo)
        self.peso = float(peso)
        self.status = status if isinstance(status, StatusTarefa) else StatusTarefa(status)
        self.nota = float(nota) if nota is not None and nota != "" else None

    def marcar_concluida(self):
        self.status = StatusTarefa.CONCLUIDA
        print(f"Tarefa '{self.titulo}' marcada como concluída!")

    def registrar_nota(self, nota):
        self.nota = float(nota)
        print(f"Nota {self.nota} registrada para '{self.titulo}'.")

    def to_csv_row(self):
        """Converte o objeto para uma lista de strings para salvar no CSV."""
        nota_str = str(self.nota) if self.nota is not None else ""
        return [
            self.id, 
            self.titulo, 
            self.descricao, 
            self.data_entrega, 
            self.disciplina_id, 
            self.tipo.value, 
            self.peso, 
            self.status.value, 
            nota_str
        ]

    def __str__(self):
        nota_display = f" | Nota: {self.nota}" if self.nota is not None else ""
        return f"[{self.status.value.upper()}] {self.titulo} ({self.tipo.value}) - Entrega: {self.data_entrega}{nota_display} (ID: {self.id})"

# --- Gerenciador (Controller) ---

class GerenciadorTarefas:
    """
    Controlador responsável por gerenciar a lista de tarefas e persistência em arquivo.
    """
    def __init__(self, arquivo_db="tarefas_db.csv"):
        self.arquivo_db = arquivo_db
        self.tarefas = []
        self.carregar_dados()

    def criar_tarefa(self, titulo, descricao, data_entrega, disciplina_id, tipo, peso):
        nova_tarefa = Tarefa(titulo, descricao, data_entrega, disciplina_id, tipo, peso)
        self.tarefas.append(nova_tarefa)
        self.salvar_dados()
        print(f"\n>> Sucesso: Tarefa '{titulo}' criada com ID {nova_tarefa.id}.")

    def listar_tarefas(self, filtro_status=None):
        print(f"\n--- Lista de Tarefas ({filtro_status if filtro_status else 'Todas'}) ---")
        encontrou = False
        for t in self.tarefas:
            if filtro_status is None or t.status == filtro_status:
                print(t)
                encontrou = True
        
        if not encontrou:
            print("Nenhuma tarefa encontrada.")
        print("-" * 50)

    def buscar_tarefa_por_id(self, id_tarefa):
        for t in self.tarefas:
            if t.id == id_tarefa:
                return t
        return None

    def concluir_tarefa(self, id_tarefa):
        tarefa = self.buscar_tarefa_por_id(id_tarefa)
        if tarefa:
            tarefa.marcar_concluida()
            self.salvar_dados()
        else:
            print("Erro: Tarefa não encontrada.")

    def salvar_dados(self):
        """Reescreve todo o CSV com o estado atual da lista."""
        with open(self.arquivo_db, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Titulo", "Descricao", "Data", "DisciplinaID", "Tipo", "Peso", "Status", "Nota"])
            for t in self.tarefas:
                writer.writerow(t.to_csv_row())

    def carregar_dados(self):
        """Lê o CSV e recria os objetos na memória."""
        if not os.path.exists(self.arquivo_db):
            return

        with open(self.arquivo_db, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None) # Pula cabeçalho
            self.tarefas = []
            for row in reader:
                if row:
                    # Reconstrói o objeto Tarefa a partir da linha do CSV
                    t = Tarefa(
                        id_tarefa=row[0],
                        titulo=row[1],
                        descricao=row[2],
                        data_entrega=row[3],
                        disciplina_id=row[4],
                        tipo=TipoTarefa(row[5]),
                        peso=row[6],
                        status=StatusTarefa(row[7]),
                        nota=row[8]
                    )
                    self.tarefas.append(t)

# --- Interface Simples (Console) ---

def main():
    gerenciador = GerenciadorTarefas()

    while True:
        print("\n=== SISTEMA DE GESTÃO DE TAREFAS (APOO) ===")
        print("1. Criar Nova Tarefa")
        print("2. Listar Todas as Tarefas")
        print("3. Listar Tarefas Pendentes")
        print("4. Concluir Tarefa")
        print("5. Sair")
        
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            print("\n--- Nova Tarefa ---")
            titulo = input("Título: ")
            desc = input("Descrição: ")
            data = input("Data de Entrega (YYYY-MM-DD): ")
            disc = input("ID da Disciplina (ex: SSC0124): ")
            
            print("Tipos: [1] Prova, [2] Trabalho, [3] Atividade")
            tipo_map = {"1": TipoTarefa.PROVA, "2": TipoTarefa.TRABALHO, "3": TipoTarefa.ATIVIDADE}
            tipo_escolha = input("Tipo: ")
            tipo = tipo_map.get(tipo_escolha, TipoTarefa.ATIVIDADE)
            
            peso = input("Peso (ex: 1.0): ") or "1.0"
            
            gerenciador.criar_tarefa(titulo, desc, data, disc, tipo, peso)

        elif opcao == "2":
            gerenciador.listar_tarefas()

        elif opcao == "3":
            gerenciador.listar_tarefas(StatusTarefa.PENDENTE)

        elif opcao == "4":
            id_t = input("Digite o ID da tarefa para concluir: ")
            gerenciador.concluir_tarefa(id_t)

        elif opcao == "5":
            print("Encerrando sistema...")
            break
        else:
            print("Opção inválida.")

if __name__ == "__main__":
    main()
