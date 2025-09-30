from pathlib import Path
from docx import Document
import pyttsx3


# ---------------- Настройки ----------------
INPUT_DOCX = "book.docx"
OUTPUT_PREFIX = "audiobook_part"
NUM_PARTS = 3


# ------------------------------------------

def read_docx_text(path: Path) -> str:
    doc = Document(str(path))
    paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paras)


def split_text_to_n_parts(text: str, n: int):
    paras = text.split("\n\n")
    total_len = len(text)
    target = total_len / n
    parts = []
    current = ""
    for p in paras:
        p = p.strip()
        if not p:
            continue
        if not current:
            current = p
            continue
        if len(current) + 2 + len(p) <= target or len(current) < 100:
            current = current + "\n\n" + p
        else:
            parts.append(current)
            current = p
    if current:
        parts.append(current)
    while len(parts) > n:
        parts[-2] += "\n\n" + parts[-1]
        parts.pop()
    while len(parts) < n:
        parts.append("")
    return parts


def save_part_with_pyttsx3(text: str, part_index: int):
    out_file = f"{OUTPUT_PREFIX}{part_index}.mp3"
    engine = pyttsx3.init()

    # Настройка голоса
    voices = engine.getProperty('voices')
    ru_voice = None
    for v in voices:
        if 'ru' in v.id.lower() or 'russian' in v.name.lower():
            ru_voice = v.id
            break
    if ru_voice:
        engine.setProperty('voice', ru_voice)
    else:
        print("Русский голос не найден, будет использован стандартный.")

    # Скорость речи (по желанию)
    rate = engine.getProperty('rate')
    engine.setProperty('rate', rate - 25)

    print(f"Сохраняем {out_file} ...")
    engine.save_to_file(text, out_file)
    engine.runAndWait()
    return Path(out_file).resolve()


def main():
    input_path = Path(INPUT_DOCX)
    if not input_path.exists():
        print(f"Файл {INPUT_DOCX} не найден в папке проекта.")
        return
    print("Читаю .docx ...")
    full_text = read_docx_text(input_path)
    print(f"Всего символов: {len(full_text)}")
    print("Делим на части...")
    parts = split_text_to_n_parts(full_text, NUM_PARTS)
    print(f"Частей для генерации: {len(parts)}")
    results = []
    for i, part_text in enumerate(parts, start=1):
        print(f"\n--- Обработка части {i}/{len(parts)} ---")
        out_path = save_part_with_pyttsx3(part_text, i)
        print(f"Сохранено: {out_path}")
        results.append(out_path)
    print("\nВсе части сгенерированы:")
    for idx, p in enumerate(results, start=1):
        print(f"Part {idx}: {p.name}")
    print("Файлы сохранены в папке проекта.")


if __name__ == "__main__":
    main()
