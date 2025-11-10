"""
Sistema de Orçamento de Aluguel - R.M Imobiliária
Desenvolvido com Orientação a Objetos em Python
"""

from abc import ABC, abstractmethod
from typing import Dict, List
import csv
from datetime import datetime


class Imovel(ABC):
    """Classe base abstrata para todos os tipos de imóveis"""
    
    def __init__(self, quartos: int = 1, vaga_garagem: bool = False):
        self._quartos = quartos
        self._vaga_garagem = vaga_garagem
        self._valor_base = 0.0
    
    @abstractmethod
    def calcular_valor_mensal(self) -> float:
        """Método abstrato para calcular o valor mensal do aluguel"""
        pass
    
    @property
    def quartos(self) -> int:
        return self._quartos
    
    @property
    def vaga_garagem(self) -> bool:
        return self._vaga_garagem
    
    @property
    def valor_base(self) -> float:
        return self._valor_base


class Apartamento(Imovel):
    """Classe para imóveis do tipo Apartamento"""
    
    VALOR_BASE_1Q = 700.00
    ACRESCIMO_2Q = 200.00
    ACRESCIMO_GARAGEM = 300.00
    DESCONTO_SEM_CRIANCAS = 0.05  # 5%
    
    def __init__(self, quartos: int = 1, vaga_garagem: bool = False, sem_criancas: bool = False):
        super().__init__(quartos, vaga_garagem)
        self._sem_criancas = sem_criancas
        self._valor_base = self.VALOR_BASE_1Q
    
    def calcular_valor_mensal(self) -> float:
        """Calcula o valor mensal do apartamento"""
        valor = self.VALOR_BASE_1Q
        
        # Acréscimo por 2 quartos
        if self._quartos == 2:
            valor += self.ACRESCIMO_2Q
        
        # Acréscimo por vaga de garagem
        if self._vaga_garagem:
            valor += self.ACRESCIMO_GARAGEM
        
        # Desconto para pessoas sem crianças
        if self._sem_criancas:
            valor *= (1 - self.DESCONTO_SEM_CRIANCAS)
        
        return valor
    
    @property
    def sem_criancas(self) -> bool:
        return self._sem_criancas


class Casa(Imovel):
    """Classe para imóveis do tipo Casa"""
    
    VALOR_BASE_1Q = 900.00
    ACRESCIMO_2Q = 250.00
    ACRESCIMO_GARAGEM = 300.00
    
    def __init__(self, quartos: int = 1, vaga_garagem: bool = False):
        super().__init__(quartos, vaga_garagem)
        self._valor_base = self.VALOR_BASE_1Q
    
    def calcular_valor_mensal(self) -> float:
        """Calcula o valor mensal da casa"""
        valor = self.VALOR_BASE_1Q
        
        # Acréscimo por 2 quartos
        if self._quartos == 2:
            valor += self.ACRESCIMO_2Q
        
        # Acréscimo por vaga de garagem
        if self._vaga_garagem:
            valor += self.ACRESCIMO_GARAGEM
        
        return valor


class Estudio(Imovel):
    """Classe para imóveis do tipo Estúdio"""
    
    VALOR_BASE = 1200.00
    VALOR_2_VAGAS = 250.00
    VALOR_VAGA_ADICIONAL = 60.00
    
    def __init__(self, vagas_estacionamento: int = 0):
        super().__init__(quartos=0, vaga_garagem=False)
        self._vagas_estacionamento = vagas_estacionamento
        self._valor_base = self.VALOR_BASE
    
    def calcular_valor_mensal(self) -> float:
        """Calcula o valor mensal do estúdio"""
        valor = self.VALOR_BASE
        
        # Acréscimo por vagas de estacionamento
        if self._vagas_estacionamento >= 2:
            valor += self.VALOR_2_VAGAS
            # Vagas adicionais além das 2 primeiras
            if self._vagas_estacionamento > 2:
                vagas_extras = self._vagas_estacionamento - 2
                valor += (vagas_extras * self.VALOR_VAGA_ADICIONAL)
        
        return valor
    
    @property
    def vagas_estacionamento(self) -> int:
        return self._vagas_estacionamento


class Orcamento:
    """Classe para gerenciar o orçamento completo do aluguel"""
    
    VALOR_CONTRATO = 2000.00
    MAX_PARCELAS_CONTRATO = 5
    MESES_ANO = 12
    
    def __init__(self, imovel: Imovel, parcelas_contrato: int = 5):
        self._imovel = imovel
        self._parcelas_contrato = min(parcelas_contrato, self.MAX_PARCELAS_CONTRATO)
        self._valor_mensal = imovel.calcular_valor_mensal()
        self._valor_parcela_contrato = self.VALOR_CONTRATO / self._parcelas_contrato
    
    def obter_resumo(self) -> Dict[str, any]:
        """Retorna um resumo completo do orçamento"""
        tipo_imovel = self._imovel.__class__.__name__
        
        resumo = {
            'tipo_imovel': tipo_imovel,
            'valor_mensal': self._valor_mensal,
            'valor_contrato': self.VALOR_CONTRATO,
            'parcelas_contrato': self._parcelas_contrato,
            'valor_parcela_contrato': self._valor_parcela_contrato,
            'total_primeiro_mes': self._valor_mensal + self._valor_parcela_contrato
        }
        
        # Adiciona informações específicas do tipo de imóvel
        if isinstance(self._imovel, Apartamento):
            resumo['quartos'] = self._imovel.quartos
            resumo['vaga_garagem'] = self._imovel.vaga_garagem
            resumo['sem_criancas'] = self._imovel.sem_criancas
        elif isinstance(self._imovel, Casa):
            resumo['quartos'] = self._imovel.quartos
            resumo['vaga_garagem'] = self._imovel.vaga_garagem
        elif isinstance(self._imovel, Estudio):
            resumo['vagas_estacionamento'] = self._imovel.vagas_estacionamento
        
        return resumo
    
    def gerar_parcelas_anuais(self) -> List[Dict[str, any]]:
        """Gera a lista de 12 parcelas mensais do orçamento"""
        parcelas = []
        
        for mes in range(1, self.MESES_ANO + 1):
            # Nos primeiros meses, adiciona a parcela do contrato
            if mes <= self._parcelas_contrato:
                valor_total = self._valor_mensal + self._valor_parcela_contrato
                parcela_contrato = self._valor_parcela_contrato
            else:
                valor_total = self._valor_mensal
                parcela_contrato = 0.0
            
            parcelas.append({
                'mes': mes,
                'valor_aluguel': self._valor_mensal,
                'parcela_contrato': parcela_contrato,
                'valor_total': valor_total
            })
        
        return parcelas
    
    def exportar_csv(self, nome_arquivo: str = 'orcamento.csv') -> str:
        """Exporta o orçamento para um arquivo CSV"""
        parcelas = self.gerar_parcelas_anuais()
        
        with open(nome_arquivo, 'w', newline='', encoding='utf-8') as arquivo:
            campos = ['mes', 'valor_aluguel', 'parcela_contrato', 'valor_total']
            escritor = csv.DictWriter(arquivo, fieldnames=campos)
            
            escritor.writeheader()
            escritor.writerows(parcelas)
        
        return nome_arquivo


# Exemplo de uso
if __name__ == "__main__":
    print("=== Sistema de Orçamento de Aluguel - R.M Imobiliária ===\n")
    
    # Exemplo 1: Apartamento com 2 quartos, garagem, sem crianças
    print("Exemplo 1: Apartamento 2 quartos com garagem (sem crianças)")
    apt = Apartamento(quartos=2, vaga_garagem=True, sem_criancas=True)
    orc1 = Orcamento(apt, parcelas_contrato=5)
    resumo1 = orc1.obter_resumo()
    print(f"Valor mensal: R$ {resumo1['valor_mensal']:.2f}")
    print(f"Parcela contrato: R$ {resumo1['valor_parcela_contrato']:.2f}")
    print(f"Total 1º mês: R$ {resumo1['total_primeiro_mes']:.2f}\n")
    
    # Exemplo 2: Casa com 2 quartos e garagem
    print("Exemplo 2: Casa 2 quartos com garagem")
    casa = Casa(quartos=2, vaga_garagem=True)
    orc2 = Orcamento(casa, parcelas_contrato=3)
    resumo2 = orc2.obter_resumo()
    print(f"Valor mensal: R$ {resumo2['valor_mensal']:.2f}")
    print(f"Parcela contrato: R$ {resumo2['valor_parcela_contrato']:.2f}")
    print(f"Total 1º mês: R$ {resumo2['total_primeiro_mes']:.2f}\n")
    
    # Exemplo 3: Estúdio com 3 vagas de estacionamento
    print("Exemplo 3: Estúdio com 3 vagas de estacionamento")
    estudio = Estudio(vagas_estacionamento=3)
    orc3 = Orcamento(estudio, parcelas_contrato=5)
    resumo3 = orc3.obter_resumo()
    print(f"Valor mensal: R$ {resumo3['valor_mensal']:.2f}")
    print(f"Parcela contrato: R$ {resumo3['valor_parcela_contrato']:.2f}")
    print(f"Total 1º mês: R$ {resumo3['total_primeiro_mes']:.2f}\n")
    
    # Exportar para CSV
    print("Exportando orçamento para CSV...")
    arquivo = orc1.exportar_csv('orcamento_exemplo.csv')
    print(f"Arquivo gerado: {arquivo}")
