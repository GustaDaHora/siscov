import json

with open("notebooks/02_teste_tfidf.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

for cell in nb.get("cells", []):
    if cell["cell_type"] == "code":
        new_source = []
        for line in cell["source"]:
            line = line.replace("df['equivalente']", "df['equivalencia_conteudo']")
            line = line.replace("df[\"equivalente\"]", "df[\"equivalencia_conteudo\"]")
            new_source.append(line)
        cell["source"] = new_source

with open("notebooks/02_teste_tfidf.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)
