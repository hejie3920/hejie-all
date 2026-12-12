import PyPDF2
import re


def find_semicolon_words(pdf_path):
    """查找包含分号的词汇条目"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            all_text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                all_text += text + "\n"

        # 查找包含分号的行
        lines = all_text.split('\n')
        semicolon_lines = []

        for line in lines:
            line = line.strip()
            if '；' in line and re.search(r'[a-zA-Z]', line) and re.search(r'[\u4e00-\u9fff]', line):
                semicolon_lines.append(line)

        print(f"找到 {len(semicolon_lines)} 行包含分号的词汇条目:")
        for i, line in enumerate(semicolon_lines[:20]):  # 只显示前20个
            print(f"{i+1}. {line}")

        # 尝试提取这些行中的单词
        print("\n尝试提取这些行中的单词:")
        for line in semicolon_lines[:10]:
            # 尝试多种模式
            patterns = [
                r'([a-zA-Z]+(?:\s+[a-zA-Z]+)*)\s+([\u4e00-\u9fff][^a-zA-Z]*)',
                r'([a-zA-Z]+)\s+([\u4e00-\u9fff][；，。、\u4e00-\u9fff]*)',
                r'(\b[a-zA-Z]+\b).*?([\u4e00-\u9fff][；，。、\u4e00-\u9fff]*)'
            ]

            found = False
            for pattern in patterns:
                matches = re.finditer(pattern, line)
                for match in matches:
                    english = match.group(1).strip()
                    chinese = match.group(2).strip()
                    if len(english.split()) <= 3:
                        print(f"  {english} -> {chinese}")
                        found = True

            if not found:
                print(f"  未能解析: {line}")

    except Exception as e:
        print(f"错误: {str(e)}")


if __name__ == "__main__":
    find_semicolon_words("pet-4.pdf")
