"""Gera as imagens SVG da galeria em static/img (sem depender de internet)."""
import os

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "img")

# nome do arquivo: (cor de fundo, cor de destaque, desenho SVG)
IMAGENS = {
    "caminhao": ("#dbeafe", "#1d4ed8",
        '<rect x="90" y="110" width="140" height="80" rx="6" fill="{c}"/>'
        '<path d="M230 130h50l30 35v25h-80z" fill="{c}" opacity=".85"/>'
        '<circle cx="140" cy="200" r="22" fill="#111"/><circle cx="270" cy="200" r="22" fill="#111"/>'
        '<circle cx="140" cy="200" r="9" fill="#ddd"/><circle cx="270" cy="200" r="9" fill="#ddd"/>'),
    "onibus": ("#fef3c7", "#d97706",
        '<rect x="70" y="100" width="260" height="95" rx="14" fill="{c}"/>'
        '<rect x="90" y="118" width="45" height="32" fill="#fff"/><rect x="145" y="118" width="45" height="32" fill="#fff"/>'
        '<rect x="200" y="118" width="45" height="32" fill="#fff"/><rect x="255" y="118" width="55" height="45" fill="#fff"/>'
        '<circle cx="130" cy="200" r="20" fill="#111"/><circle cx="270" cy="200" r="20" fill="#111"/>'),
    "estrada": ("#e5e7eb", "#374151",
        '<path d="M150 60h100l70 190H80z" fill="{c}"/>'
        '<path d="M200 70v30M200 120v35M200 175v45" stroke="#fde047" stroke-width="8" stroke-linecap="round"/>'),
    "combustivel": ("#fee2e2", "#dc2626",
        '<rect x="140" y="80" width="90" height="140" rx="8" fill="{c}"/>'
        '<rect x="155" y="95" width="60" height="40" fill="#fff"/>'
        '<path d="M230 110h25a15 15 0 0 1 15 15v60a10 10 0 0 0 20 0v-70l-20-25" fill="none" stroke="{c}" stroke-width="8"/>'),
    "mapa": ("#dcfce7", "#16a34a",
        '<path d="M80 90l80-20 80 20 80-20v140l-80 20-80-20-80 20z" fill="{c}" opacity=".35"/>'
        '<path d="M160 70v140M240 90v140" stroke="{c}" stroke-width="3"/>'
        '<path d="M200 80a30 30 0 0 1 30 30c0 25-30 55-30 55s-30-30-30-55a30 30 0 0 1 30-30z" fill="{c}"/>'
        '<circle cx="200" cy="110" r="11" fill="#fff"/>'),
    "armazem": ("#ede9fe", "#7c3aed",
        '<path d="M70 120l130-55 130 55v100H70z" fill="{c}"/>'
        '<rect x="150" y="150" width="100" height="70" fill="#fff"/>'
        '<path d="M150 170h100M150 190h100M150 210h100" stroke="{c}" stroke-width="4"/>'),
    "container": ("#ffedd5", "#ea580c",
        '<rect x="80" y="100" width="240" height="110" rx="4" fill="{c}"/>'
        '<path d="M110 100v110M140 100v110M170 100v110M200 100v110M230 100v110M260 100v110M290 100v110" stroke="#fff" stroke-width="4" opacity=".6"/>'),
    "manutencao": ("#f1f5f9", "#475569",
        '<circle cx="200" cy="150" r="55" fill="none" stroke="{c}" stroke-width="22" stroke-dasharray="18 12"/>'
        '<circle cx="200" cy="150" r="32" fill="{c}"/><circle cx="200" cy="150" r="12" fill="#fff"/>'),
    "relogio": ("#cffafe", "#0891b2",
        '<circle cx="200" cy="150" r="75" fill="#fff" stroke="{c}" stroke-width="12"/>'
        '<path d="M200 150V105M200 150l30 20" stroke="{c}" stroke-width="10" stroke-linecap="round"/>'),
    "encomenda": ("#fae8ff", "#c026d3",
        '<path d="M110 120l90-40 90 40v90l-90 40-90-40z" fill="{c}"/>'
        '<path d="M110 120l90 40 90-40M200 160v90" stroke="#fff" stroke-width="5" fill="none"/>'),
    "volante": ("#d1fae5", "#059669",
        '<circle cx="200" cy="150" r="80" fill="none" stroke="{c}" stroke-width="16"/>'
        '<circle cx="200" cy="150" r="18" fill="{c}"/>'
        '<path d="M200 150L130 175M200 150l70 25M200 150V70" stroke="{c}" stroke-width="14" stroke-linecap="round"/>'),
    "rota": ("#fef9c3", "#ca8a04",
        '<circle cx="100" cy="220" r="16" fill="{c}"/><circle cx="300" cy="80" r="16" fill="{c}"/>'
        '<path d="M100 220C100 130 200 240 200 150S300 170 300 80" fill="none" stroke="{c}" stroke-width="8" stroke-dasharray="14 10" stroke-linecap="round"/>'),
}


def main():
    os.makedirs(PASTA, exist_ok=True)
    for nome, (fundo, cor, desenho) in IMAGENS.items():
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">'
            f'<rect width="400" height="300" fill="{fundo}"/>'
            + desenho.replace("{c}", cor)
            + "</svg>"
        )
        with open(os.path.join(PASTA, f"{nome}.svg"), "w", encoding="utf-8") as f:
            f.write(svg)
    print(f"{len(IMAGENS)} imagens geradas em {PASTA}")


if __name__ == "__main__":
    main()
