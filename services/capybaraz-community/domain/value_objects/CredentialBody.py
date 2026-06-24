from enum import Enum


class CredentialBody(str, Enum):
    CRM = "CRM"    # Medicina
    CRN = "CRN"    # Nutrição
    CREF = "CREF"  # Educação Física
    CRO = "CRO"    # Odontologia
    CRP = "CRP"    # Psicologia
    COREN = "COREN"  # Enfermagem
    CRF = "CRF"    # Farmácia
    CFBM = "CFBM"  # Biomedicina
    OTHER = "OTHER"
