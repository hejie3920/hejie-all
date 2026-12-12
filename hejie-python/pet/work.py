import PyPDF2
import re
import sys
import os
from openpyxl import Workbook


def is_valid_word(word):
    """验证是否是有效的英文单词"""
    # 过滤掉一些明显不是单词的内容
    if not word:
        return False

    # 只保留包含字母的单词
    if not re.search(r'[a-zA-Z]', word):
        return False

    # 过滤掉纯数字
    if word.isdigit():
        return False

    # 过滤掉过短的单词（长度小于2）
    if len(word) < 2:
        return False

    # 过滤掉全大写的单词（但允许单个字母如 I, A）
    if word.isupper() and len(word) > 1:
        return False

    # 过滤掉包含过多特殊字符的内容
    special_char_count = len(re.findall(r'[^a-zA-Z\s\-\']', word))
    if special_char_count > len(word) * 0.3:  # 如果特殊字符超过30%
        return False

    return True


def extract_words_from_pdf(pdf_path, output_path):
    """
    从PDF文件中提取所有英文单词，并保存到Excel文件

    Args:
        pdf_path (str): PDF文件路径
        output_path (str): 输出Excel文件路径
    """
    try:
        # 检查PDF文件是否存在
        if not os.path.exists(pdf_path):
            print(f"错误：PDF文件 {pdf_path} 不存在")
            return False

        print(f"正在读取PDF文件: {pdf_path}")

        # 打开PDF文件
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            # 提取所有页面的文本
            all_text = ""
            total_pages = len(pdf_reader.pages)
            print(f"PDF文件共有 {total_pages} 页")

            for page_num in range(total_pages):
                try:
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    all_text += text + "\n"

                    # 显示进度
                    if (page_num + 1) % 10 == 0 or page_num == total_pages - 1:
                        print(f"已处理 {page_num + 1}/{total_pages} 页")

                except Exception as e:
                    print(f"处理第 {page_num + 1} 页时出现错误: {str(e)}")
                    continue

        print("正在提取单词...")

        # 分行处理以更好地处理格式
        lines = all_text.split('\n')
        all_words_dict = {}  # 使用字典存储单词，key是小写形式，value是原始形式

        for line in lines:
            # 清理行文本
            line = re.sub(r'[""''""'']+', '', line)

            # 多种提取模式
            # 1. 提取独立的英文单词
            single_words = re.findall(r'\b[a-zA-Z]+\b', line)
            for word in single_words:
                if is_valid_word(word):
                    # 使用小写作为key，但保存原始形式
                    key = word.lower()
                    if key not in all_words_dict:
                        all_words_dict[key] = word

            # 2. 特别处理英文单词紧跟中文的情况（如 "sign签名"）
            # 匹配英文单词后面直接跟着中文字符的情况
            chinese_pattern = re.findall(r'([a-zA-Z]+)[\u4e00-\u9fff]', line)
            for word in chinese_pattern:
                if is_valid_word(word):
                    key = word.lower()
                    if key not in all_words_dict:
                        all_words_dict[key] = word

            # 注释掉单词组提取逻辑
            # # 3. 提取用连字符连接的单词组
            # hyphen_phrases = re.findall(r'\b[a-zA-Z]+(?:-[a-zA-Z]+)+\b', line)
            # for phrase in hyphen_phrases:
            #     parts = phrase.split('-')
            #     if all(is_valid_word(part) for part in parts):
            #         # 将连字符替换为空格，保持原始大小写
            #         phrase_with_space = phrase.replace('-', ' ')
            #         key = phrase_with_space.lower()
            #         if key not in all_words_dict:
            #             all_words_dict[key] = phrase_with_space

            # # 4. 提取空格分隔的常见单词组（限制在2-3个单词）
            # # 匹配类似 "ice cream", "credit card" 的词组
            # space_phrases = re.findall(r'\b[a-zA-Z]+(?:\s+[a-zA-Z]+){1,2}\b', line)
            # for phrase in space_phrases:
            #     parts = phrase.split()
            #     # 检查是否是有效的单词组（每个部分都是有效单词）
            #     if len(parts) <= 3 and all(is_valid_word(part) for part in parts):
            #         # 检查是否可能是一个单词组（通过检查是否在中文之前）
            #         if re.search(phrase + r'\s*[\u4e00-\u9fff]', line):
            #             key = phrase.lower()
            #             if key not in all_words_dict:
            #                 all_words_dict[key] = phrase

        print(f"提取到 {len(all_words_dict)} 个唯一单词")

        # 按字母顺序排序（基于小写形式），但保留原始大小写
        sorted_keys = sorted(all_words_dict.keys())
        final_words = [all_words_dict[key] for key in sorted_keys]

        # 创建Excel工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "Words"

        # 将单词写入Excel文件（从A1开始，竖着排放）
        for i, word in enumerate(final_words):
            ws[f'A{i + 1}'] = word

        # 保存Excel文件
        wb.save(output_path)

        print(f"成功提取 {len(final_words)} 个单词")
        print(f"结果已保存到: {output_path}")

        # 显示前50个单词作为预览
        print(f"\n前50个单词预览:")
        for i, word in enumerate(final_words[:50]):
            print(f"{i+1:3d}. {word}")

        # 检查是否包含特定单词
        check_words = ['sign', 'type', 'run', 'meet']
        print(f"\n检查特定单词是否存在:")
        for word in check_words:
            # 搜索时忽略大小写
            found = False
            for idx, w in enumerate(final_words):
                if w.lower() == word.lower():
                    print(f"  {word} - 存在 (位置: {idx + 1}, 形式: {w})")
                    found = True
                    break
            if not found:
                print(f"  {word} - 不存在")

        if len(final_words) > 50:
            print(f"\n... 还有 {len(final_words) - 50} 个单词")

        return True

    except Exception as e:
        print(f"处理PDF文件时发生错误: {str(e)}")
        return False


def main():
    """主函数"""
    pdf_path = "pet-44.pdf"
    output_path = "output.xlsx"

    print("开始处理PDF文件...")
    success = extract_words_from_pdf(pdf_path, output_path)

    if success:
        print("处理完成！")
    else:
        print("处理失败！")


if __name__ == "__main__":
    main()
