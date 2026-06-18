import re
import os

def parse_ppc_ufr(raw_file_path):
    with open(raw_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    disciplines = []
    current_disc = None
    state = "IDLE"
    
    # Pre-requisite mapping (manually extracted from the matrix viewed earlier)
    # This is a bit tedious but safer than parsing the complex tables
    prereqs = {
        "Linguagem de Programação": "Algoritmos e Programação",
        "Estruturas de Dados": "Linguagem de Programação",
        "Programação Orientada a Objetos": "Linguagem de Programação",
        "Banco de Dados II": "Banco de Dados I",
        "Análise e Projeto de Software": "Fundamentos de Engenharia de Software",
        "Programação Web II": "Programação Web I",
        "Verificação e Validação de Software": "Qualidade de Software",
        "Integração de Aplicações": "Arquitetura de Software",
        "Gerência de Configuração de Software": "Fundamentos de Engenharia de Software",
        # ... adding common ones
    }

    # Semester mapping (manually extracted from matrix)
    semesters = {
        "Língua Inglesa": 1, "Tópicos de Matemática": 1, "Algoritmos e Programação": 1, 
        "Fundamentos de Engenharia de Sistemas": 1, "Projeto Integrador de Extensão I": 1,
        "Estatística Aplicada": 2, "Arquitetura e Organização de Computadores": 2, 
        "Linguagem de Programação": 2, "Fundamentos de Engenharia de Software": 2, 
        "Projeto Integrador de Extensão II": 2,
        "Metodologia Científica": 3, "Estruturas de Dados": 3, "Banco de Dados I": 3, 
        "Programação Orientada a Objetos": 3, "Projeto Integrador de Extensão III": 3,
        "Elaboração e Análise de Projetos Econômicos": 4, "Sistemas Operacionais": 4, 
        "Banco de Dados II": 4, "Engenharia de Requisitos": 4, "Projeto Integrador de Extensão IV": 4,
        "Sistemas de Informações Contábeis": 5, "Redes de Computadores": 5, 
        "Análise e Projeto de Software": 5, "Programação Web I": 5, "Projeto Integrador de Extensão V": 5,
        "Mercado de Software": 6, "Ciência de Dados": 6, "Qualidade de Software": 6, "Programação Web II": 6,
        "Empreendedorismo e Rede de Cooperação": 7, "Bancos de Dados Não Convencionais": 7, 
        "Gestão de Projetos de Software": 7, "Verificação e Validação de Software": 7,
        "Gestão da Pequena e Média Empresa": 8, "Interação Humano-Computador": 8, 
        "Desenvolvimento de Software para Dispositivos Móveis": 8, "Integração de Aplicações": 8, 
        "Gerência de Configuração de Software": 8
    }

    # Areas of knowledge mapping (standardized)
    areas = {
        "Algoritmos": "Algoritmos e Programação",
        "Programação": "Algoritmos e Programação",
        "Software": "Engenharia de Software",
        "Sistemas": "Engenharia de Software",
        "Dados": "Banco de Dados",
        "Banco": "Banco de Dados",
        "Matemática": "Matemática",
        "Cálculo": "Matemática",
        "Estatística": "Matemática",
        "Redes": "Infraestrutura / Redes",
        "Hardware": "Infraestrutura / Hardware",
        "Arquitetura": "Infraestrutura / Hardware", # Most hardware ones start with Arquitetura
        "Operacionais": "Infraestrutura / SO",
        "Web": "Algoritmos e Programação",
        "Móveis": "Algoritmos e Programação",
        "Gestão": "Gestão e Negócios",
        "Econômicos": "Gestão e Negócios",
        "Contábeis": "Gestão e Negócios",
        "Mercado": "Gestão e Negócios",
        "Inglesa": "Formação Geral",
        "Metodologia": "Formação Geral",
        "Extensão": "Extensão",
        "Libras": "Formação Geral",
        "Étnico": "Formação Geral",
        "Direitos": "Formação Geral",
        "História": "Formação Geral",
        "Ambiental": "Formação Geral",
    }

    def get_area(name):
        for key, val in areas.items():
            if key in name:
                return val
        return "Outros"

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if line == "Componente Curricular":
            if current_disc and current_disc["nome"] and "Unidade Acadêmica" not in current_disc["nome"]:
                disciplines.append(current_disc)
            
            i += 1
            while i < len(lines) and (not lines[i].strip() or "UNIVERSIDADE" in lines[i] or re.match(r'^\d+$', lines[i].strip())):
                i += 1
            
            if i < len(lines):
                name = lines[i].strip()
                current_disc = {"nome": name, "ch_t": "0", "ch_p": "0", "ch_ead": "0", "total": "0", "ementa": ""}
                state = "WAITING_FOR_CH"
        
        elif state == "WAITING_FOR_CH" and "Educação a distância" in line:
            k = i + 1
            nums = []
            while len(nums) < 5 and k < len(lines) and k < i + 15:
                l = lines[k].strip()
                if re.match(r'^\d+$', l):
                    val = int(l)
                    # Page numbers in this PPC are usually 100-200. CH values are 0, 32, 64.
                    # Exception: Total CH can be 3200 but we look for T,P,AC,EXT,EAD first.
                    if val < 100: 
                        nums.append(l)
                k += 1
            
            if len(nums) >= 5:
                current_disc["ch_t"] = nums[0]
                current_disc["ch_p"] = nums[1]
                current_disc["ch_ead"] = nums[4]
            
            # Find Total
            while k < len(lines) and k < i + 30:
                if "Total" in lines[k]:
                    m = k + 1
                    while m < len(lines) and not lines[m].strip(): m += 1
                    if m < len(lines):
                        match_total = re.search(r'(\d+)', lines[m])
                        if match_total:
                            current_disc["total"] = match_total.group(1)
                    break
                k += 1
            state = "WAITING_FOR_EMENTA"
            i = k # jump to after CH
        
        elif state == "WAITING_FOR_EMENTA" and line == "Ementa":
            j = i + 1
            ementa_lines = []
            while j < len(lines) and "BIBLIOGRAFIA BÁSICA" not in lines[j] and "Componente Curricular" not in lines[j]:
                l = lines[j].strip()
                if "UNIVERSIDADE FEDERAL DE RONDONÓPOLIS" in l or "PRÓ-REITORIA" in l or "DIRETORIA" in l or re.match(r'^\d+$', l):
                    pass
                else:
                    if l: ementa_lines.append(l)
                j += 1
            current_disc["ementa"] = " ".join(ementa_lines)
            state = "IDLE"
            i = j - 1
            
        i += 1
    
    if current_disc and current_disc["nome"] and "Unidade Acadêmica" not in current_disc["nome"]:
        disciplines.append(current_disc)

    # Filtering valid disciplines
    disciplines = [d for d in disciplines if len(d["ementa"]) > 20]

    # Filtering and structuring
    output_path = "data/processed/PPCs/PPC_Engenharia_de_Software_UFR_Resumo.txt"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("RESUMO ESTRUTURADO — PPC ENGENHARIA DE SOFTWARE (UFR)\n")
        f.write("Produzido para uso no projeto de Estágio: Automação da Covalidação de Disciplinas\n")
        f.write("Fonte: PPC_Engenharia_de_Software_UFR.pdf (vigência 2023, campus Rondonópolis)\n\n")
        
        f.write("SEÇÃO 1 — IDENTIFICAÇÃO DO CURSO\n\n")
        f.write("Instituição         : Universidade Federal de Rondonópolis (UFR)\n")
        f.write("Curso               : Bacharelado em Engenharia de Software\n")
        f.write("Unidade acadêmica   : ICEN (Instituto de Ciências Exatas e Naturais)\n")
        f.write("Campus              : Rondonópolis\n")
        f.write("Modalidade          : Presencial (com inserção de EaD de ~30%)\n")
        f.write("Carga horária total : 3.200 horas\n")
        f.write("Implementação PPC   : 2023\n\n")
        
        f.write("SEÇÃO 3 — DATASET DE DISCIPLINAS\n")
        f.write("Formato de cada registro:\n")
        f.write("  NOME | SEMESTRE | CH_TOTAL | CH_T | CH_PD | CH_EaD | CRÉDITOS | PRÉ-REQUISITO | ÁREA\n")
        f.write("  EMENTA (texto completo para NLP)\n\n")
        
        # Sort disciplines by semester if possible
        disciplines.sort(key=lambda x: semesters.get(x["nome"], 99))
        
        current_sem = 0
        for idx, d in enumerate(disciplines):
            sem = semesters.get(d["nome"], "Optativa/Outros")
            if sem != current_sem:
                current_sem = sem
                f.write(f"\n{'-'*80}\n")
                f.write(f"{sem}º SEMESTRE (ou Optativa)\n")
                f.write(f"{'-'*80}\n\n")
            
            cred = int(d["total"]) // 16 if d["total"].isdigit() else 4
            prereq = prereqs.get(d["nome"], "—")
            area = get_area(d["nome"])
            
            f.write(f"[{idx+1}] {d['nome']}\n")
            f.write(f"  Semestre    : {sem}\n")
            f.write(f"  CH_Total    : {d['total']}h | CH_T: {d['ch_t']}h | CH_PD: {d['ch_p']}h | CH_EaD: {d['ch_ead']}h | Créditos: {cred}\n")
            f.write(f"  Pré-req     : {prereq}\n")
            f.write(f"  Área        : {area}\n")
            f.write(f"  EMENTA      : {d['ementa']}\n\n")

    print(f"File created: {output_path}")

if __name__ == "__main__":
    parse_ppc_ufr("data/processed/PPCs/PPC_Engenharia_de_Software_UFR_Raw.txt")
