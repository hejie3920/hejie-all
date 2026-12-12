import PyPDF2
import re


def analyze_new_pdf_content(pdf_path):
    """分析PDF内容，找出英文单词和中文解释的模式"""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            print(f"PDF总页数: {len(pdf_reader.pages)}")

            # 提取前几页的内容看看格式
            for page_num in range(min(3, len(pdf_reader.pages))):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                print(f"\n=== 第{page_num + 1}页内容样例 ===")
                print(text[:1000])  # 显示前1000个字符
                print("=" * 50)

                # 尝试找出英文单词+中文解释的模式
                lines = text.split('\n')
                print(f"\n第{page_num + 1}页中可能的英文+中文模式:")
                for i, line in enumerate(lines[:20]):  # 只看前20行
                    line = line.strip()
                    if line and re.search(r'[a-zA-Z]+.*[\u4e00-\u9fff]', line):
                        print(f"第{i+1}行: {line}")

    except Exception as e:
        print(f"分析PDF时发生错误: {str(e)}")


if __name__ == "__main__":
    analyze_new_pdf_content("pet/new-pet.pdf")
