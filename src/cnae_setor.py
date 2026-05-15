"""
Mapeamento CNAE -> Setor + índice de crescimento setorial (proxy)
Baseado na seção da CNAE (primeiros 2 dígitos do código).
"""

# Mapeamento prefixo CNAE -> Setor
# Fonte: estrutura CNAE 2.3 (IBGE/CONCLA), agrupado por seção
CNAE_PREFIX_TO_SETOR = {
    # Seção A - Agropecuária
    "01": "Agropecuária", "02": "Agropecuária", "03": "Agropecuária",
    # Seção B - Indústrias extrativas
    "05": "Indústria Extrativa", "06": "Indústria Extrativa",
    "07": "Indústria Extrativa", "08": "Indústria Extrativa", "09": "Indústria Extrativa",
    # Seção C - Indústrias de transformação
    "10": "Alimentos e Bebidas", "11": "Alimentos e Bebidas", "12": "Alimentos e Bebidas",
    "13": "Têxtil e Vestuário", "14": "Têxtil e Vestuário", "15": "Têxtil e Vestuário",
    "16": "Madeira e Papel", "17": "Madeira e Papel", "18": "Madeira e Papel",
    "19": "Química e Petroquímica", "20": "Química e Petroquímica", "21": "Química e Petroquímica",
    "22": "Borracha e Plástico", "23": "Materiais de Construção",
    "24": "Metalurgia", "25": "Metalurgia",
    "26": "Eletroeletrônicos", "27": "Eletroeletrônicos",
    "28": "Máquinas e Equipamentos", "29": "Veículos e Autopeças", "30": "Veículos e Autopeças",
    "31": "Móveis e Diversos", "32": "Móveis e Diversos", "33": "Móveis e Diversos",
    # Seção D / E - Utilidades
    "35": "Utilidades (Energia, Água)", "36": "Utilidades (Energia, Água)",
    "37": "Utilidades (Energia, Água)", "38": "Utilidades (Energia, Água)", "39": "Utilidades (Energia, Água)",
    # Seção F - Construção
    "41": "Construção Civil", "42": "Construção Civil", "43": "Construção Civil",
    # Seção G - Comércio
    "45": "Comércio de Veículos", "46": "Comércio Atacadista", "47": "Comércio Varejista",
    # Seção H - Transporte
    "49": "Transporte e Logística", "50": "Transporte e Logística",
    "51": "Transporte e Logística", "52": "Transporte e Logística", "53": "Transporte e Logística",
    # Seção I - Alojamento e alimentação
    "55": "Alojamento e Alimentação", "56": "Alojamento e Alimentação",
    # Seção J - Informação e comunicação
    "58": "Tecnologia e Comunicação", "59": "Tecnologia e Comunicação", "60": "Tecnologia e Comunicação",
    "61": "Tecnologia e Comunicação", "62": "Tecnologia e Comunicação", "63": "Tecnologia e Comunicação",
    # Seção K - Atividades financeiras
    "64": "Serviços Financeiros", "65": "Serviços Financeiros", "66": "Serviços Financeiros",
    # Seção L - Atividades imobiliárias
    "68": "Imobiliário",
    # Seção M / N - Serviços profissionais e administrativos
    "69": "Serviços Profissionais", "70": "Serviços Profissionais", "71": "Serviços Profissionais",
    "72": "Serviços Profissionais", "73": "Serviços Profissionais", "74": "Serviços Profissionais",
    "75": "Serviços Profissionais",
    "77": "Serviços Administrativos", "78": "Serviços Administrativos", "79": "Serviços Administrativos",
    "80": "Serviços Administrativos", "81": "Serviços Administrativos", "82": "Serviços Administrativos",
    # Seção P / Q - Educação e saúde
    "85": "Educação", "86": "Saúde", "87": "Saúde", "88": "Saúde",
    # Seção R / S - Outros serviços
    "90": "Serviços Diversos", "91": "Serviços Diversos", "92": "Serviços Diversos",
    "93": "Serviços Diversos", "94": "Serviços Diversos", "95": "Serviços Diversos",
    "96": "Serviços Diversos",
}

# Proxy de crescimento setorial (baseado em conhecimento de domínio sobre
# desempenho típico setorial pós-2023 no Brasil). Escala 0-100.
SETOR_CRESCIMENTO_PROXY = {
    "Agropecuária": 72,
    "Indústria Extrativa": 65,
    "Alimentos e Bebidas": 70,
    "Têxtil e Vestuário": 50,
    "Madeira e Papel": 55,
    "Química e Petroquímica": 60,
    "Borracha e Plástico": 55,
    "Materiais de Construção": 58,
    "Metalurgia": 60,
    "Eletroeletrônicos": 68,
    "Máquinas e Equipamentos": 62,
    "Veículos e Autopeças": 65,
    "Móveis e Diversos": 50,
    "Utilidades (Energia, Água)": 75,
    "Construção Civil": 63,
    "Comércio de Veículos": 60,
    "Comércio Atacadista": 65,
    "Comércio Varejista": 58,
    "Transporte e Logística": 67,
    "Alojamento e Alimentação": 60,
    "Tecnologia e Comunicação": 85,
    "Serviços Financeiros": 78,
    "Imobiliário": 62,
    "Serviços Profissionais": 70,
    "Serviços Administrativos": 60,
    "Educação": 65,
    "Saúde": 80,
    "Serviços Diversos": 55,
    "Não Identificado": 55,
}


def cnae_to_setor(cnae):
    """Retorna o nome do setor para um código CNAE (int, float ou string)."""
    if cnae is None or (isinstance(cnae, float) and cnae != cnae):  # NaN
        return "Não Identificado"
    try:
        cnae_str = str(int(cnae)).zfill(7)
        prefix = cnae_str[:2]
        return CNAE_PREFIX_TO_SETOR.get(prefix, "Não Identificado")
    except (ValueError, TypeError):
        return "Não Identificado"


def setor_to_crescimento(setor):
    """Retorna o índice proxy de crescimento setorial."""
    return SETOR_CRESCIMENTO_PROXY.get(setor, 55)
