import PyPDF2
import re
import sys
import os
from openpyxl import load_workbook


def clean_and_merge_text(text):
    """清理并合并被断开的单词"""
    # 移除页面标题和页码
    text = re.sub(r'Page\s+\d+\s+of\s+\d+.*?2012',
                  '', text, flags=re.IGNORECASE)
    text = re.sub(r'Cambridge English.*?Schools',
                  '', text, flags=re.IGNORECASE)
    text = re.sub(r'Vocabular\s*y\s*List', '', text, flags=re.IGNORECASE)

    # 处理常见的断词模式
    # 合并像 "babysi t" -> "babysit", "babysitte r" -> "babysitter"
    text = re.sub(r'\b(\w+)si\s+t\b', r'\1sit', text)
    text = re.sub(r'\b(\w+)sitte\s+r\b', r'\1sitter', text)
    text = re.sub(r'\b(\w+)te\s+r\b', r'\1ter', text)
    text = re.sub(r'\b(\w+)ing\s+ly\b', r'\1ingly', text)
    text = re.sub(r'\b(\w+)m\s+ent\b', r'\1ment', text)
    text = re.sub(r'\b(\w+)n\s+ce\b', r'\1nce', text)
    text = re.sub(r'\b(\w+)t\s+ing\b', r'\1ting', text)
    text = re.sub(r'\b(\w+)e\s+d\b', r'\1ed', text)
    text = re.sub(r'\b(\w+)s\s+s\b', r'\1ss', text)
    text = re.sub(r'\b(\w+)l\s+ly\b', r'\1lly', text)
    text = re.sub(r'\b(\w+)u\s+al\b', r'\1ual', text)
    text = re.sub(r'\b(\w+)o\s+us\b', r'\1ous', text)
    text = re.sub(r'\b(\w+)i\s+ng\b', r'\1ing', text)
    text = re.sub(r'\b(\w+)e\s+rs\b', r'\1ers', text)
    text = re.sub(r'\b(\w+)y\s+thing\b', r'\1ything', text)
    text = re.sub(r'\b(\w+)y\s+more\b', r'\1ymore', text)
    text = re.sub(r'\b(\w+)y\s+where\b', r'\1ywhere', text)
    text = re.sub(r'\b(\w+)y\s+body\b', r'\1ybody', text)
    text = re.sub(r'\b(\w+)y\s+one\b', r'\1yone', text)

    # 处理常见的复合词断词
    text = re.sub(r'\back\s+pack\b', 'backpack', text)
    text = re.sub(r'\back\s+ground\b', 'background', text)
    text = re.sub(r'\bdown\s+town\b', 'downtown', text)
    text = re.sub(r'\bup\s+stairs\b', 'upstairs', text)
    text = re.sub(r'\bdown\s+stairs\b', 'downstairs', text)

    return text


def is_valid_complete_word(word):
    """更严格的单词验证 - 只保留完整的、常见的英语单词"""

    # 基本长度检查
    if len(word) < 2:
        return False

    # 明确的无效词汇列表（包括断词片段、语法标记等）
    invalid_words = {
        # 语法标记
        'adj', 'adv', 'prep', 'conj', 'det', 'pron', 'interj', 'v', 'n',

        # 常见断词片段
        'accid', 'addres', 'al', 'althy', 'aman', 'amaz', 'amazi', 'ambulanc',
        'amoun', 'amusi', 'ance', 'anno', 'answe', 'antiqu', 'anym', 'anythi',
        'anywhe', 'apartme', 'apartmen', 'aphy', 'appe', 'appli', 'applicatio',
        'appoi', 'appointme', 'ar', 'arance', 'archite', 'ard', 'arding',
        'ared', 'argume', 'arian', 'ary', 'ase', 'ashamed', 'assistan', 'ast',
        'ath', 'athle', 'atmosphe', 'atten', 'attentio', 'attitud', 'attractio',
        'australi', 'autho', 'aut', 'av', 'awak', 'ay', 'ays', 'babysi',
        'babysitte', 'bagg', 'balcon', 'balloo', 'bana', 'bankin', 'barbar',
        'basebal', 'bathin', 'bath', 'nc', 'nke', 'catio', 'tion', 'sion',

        # 词根和后缀片段
        'ing', 'ed', 'er', 'est', 'ly', 'ness', 'ment', 'ful', 'less',
        'tion', 'sion', 'ous', 'ive', 'ant', 'ent', 'ism', 'ist', 'ogy',
        'able', 'ible', 'age', 'ard', 'ish', 'ile', 'ine', 'ite',

        # 单字母和双字母片段（除了有效的短单词）
        'th', 'ng', 'st', 're', 've', 'll', 'd', 't', 's', 'n', 'm',

        # PDF相关词汇
        'ambridgeenglish', 'cambridge', 'vocabular', 'preliminary', 'english'
    }

    word_lower = word.lower()
    if word_lower in invalid_words:
        return False

    # 只保留常见的1-3字母单词
    short_valid_words = {
        'a', 'an', 'am', 'as', 'at', 'be', 'by', 'do', 'go', 'he', 'hi',
        'if', 'in', 'is', 'it', 'me', 'my', 'no', 'of', 'on', 'or', 'so',
        'to', 'up', 'us', 'we', 'add', 'age', 'all', 'and', 'any', 'are',
        'art', 'ask', 'bad', 'bag', 'bar', 'bat', 'bed', 'big', 'bit', 'box',
        'boy', 'bus', 'but', 'buy', 'can', 'car', 'cat', 'cut', 'day', 'did',
        'dog', 'eat', 'egg', 'end', 'eye', 'far', 'fat', 'few', 'fit', 'fly',
        'for', 'fun', 'get', 'got', 'had', 'has', 'hat', 'her', 'him', 'his',
        'hit', 'hot', 'how', 'ice', 'job', 'key', 'kid', 'law', 'leg', 'let',
        'lie', 'lot', 'low', 'man', 'map', 'may', 'mix', 'new', 'not', 'now',
        'odd', 'off', 'old', 'one', 'our', 'out', 'own', 'pay', 'pen', 'pet',
        'put', 'ran', 'red', 'run', 'sad', 'sat', 'saw', 'say', 'sea', 'see',
        'set', 'she', 'sit', 'six', 'sky', 'sun', 'tea', 'ten', 'the', 'top',
        'try', 'two', 'use', 'war', 'was', 'way', 'who', 'why', 'win', 'yes',
        'yet', 'you', 'zoo'
    }

    # 如果是1-3字母单词，必须在允许列表中
    if len(word) <= 3 and word_lower not in short_valid_words:
        return False

    # 过滤明显的断词模式
    # 以常见断词结尾的模式
    if re.match(r'.*[bcdfghjklmnpqrstvwxyz]{2,}$', word_lower):
        # 但保留一些有效的以辅音结尾的单词
        valid_consonant_endings = {
            'with', 'much', 'such', 'each', 'both', 'than', 'when', 'then',
            'back', 'work', 'part', 'last', 'best', 'next', 'left', 'right',
            'black', 'white', 'small', 'great', 'first', 'school', 'world'
        }
        if word_lower not in valid_consonant_endings:
            return False

    # 过滤看起来像词根的单词
    if re.match(r'^(un|re|pre|dis|mis|over|under|out|up|in|non)$', word_lower):
        return False

    # 确保单词格式正确
    if not re.match(r'^[a-zA-Z]+(-[a-zA-Z]+)*$', word):
        return False

    # 过滤掉过长的单词
    if len(word) > 20:
        return False

    # 必须包含至少一个元音（除了一些特殊情况）
    vowels = 'aeiou'
    if not any(v in word_lower for v in vowels):
        # 保留一些没有元音但有效的单词
        no_vowel_valid = {'by', 'my', 'fly', 'try', 'dry', 'cry', 'sky', 'shy'}
        if word_lower not in no_vowel_valid:
            return False

    # 过滤明显不完整的单词（以元音结尾但看起来被截断）
    incomplete_patterns = [
        r'^.+[aeiou]$',  # 以单个元音结尾
    ]

    # 但有些以元音结尾的单词是正确的
    valid_vowel_endings = {
        'be', 'he', 'me', 'we', 'she', 'the', 'are', 'use', 'see', 'free',
        'tree', 'agree', 'three', 'coffee', 'office', 'police', 'notice',
        'practice', 'service', 'exercise', 'name', 'time', 'home', 'come',
        'some', 'give', 'live', 'love', 'move', 'nice', 'face', 'place',
        'race', 'space', 'dance', 'chance', 'change', 'orange', 'large',
        'age', 'page', 'stage', 'image', 'language', 'message', 'package',
        'college', 'knowledge', 'village', 'damage', 'manage', 'courage'
    }

    # 检查是否看起来像被截断的单词
    if len(word) >= 4 and word_lower.endswith(tuple('aeiou')):
        if word_lower not in valid_vowel_endings:
            # 进一步检查是否看起来像断词
            if len(word) <= 6:  # 短词更可能是断词
                return False

    return True


def extract_words_from_pdf_to_excel(pdf_path, excel_path):
    """
    从PDF文件中提取所有有效单词，去重并按字母顺序写入到指定Excel文件的A列第5行开始
    """
    try:
        # 检查PDF文件是否存在
        if not os.path.exists(pdf_path):
            print(f"错误：PDF文件 {pdf_path} 不存在")
            return False

        # 打开PDF文件
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            # 提取所有页面的文本
            all_text = ""
            total_pages = len(pdf_reader.pages)
            print(f"正在处理PDF文件，共{total_pages}页...")

            for page_num in range(total_pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                all_text += text + "\n"
                if page_num % 10 == 0:  # 每10页显示一次进度
                    print(f"已处理第{page_num + 1}页")

        print("正在清理和合并文本...")
        # 清理文本
        cleaned_text = clean_and_merge_text(all_text)

        print("正在提取有效单词...")

        # 提取单词
        words = re.findall(
            r'\b[a-zA-Z]+(?:[-\'][a-zA-Z]+)*\b', cleaned_text.lower())

        # 过滤有效单词
        valid_words = [word for word in words if is_valid_complete_word(word)]

        # 去重并按字母顺序排序
        unique_words = sorted(set(valid_words))

        print(f"原始单词数: {len(words)}")
        print(f"有效单词数: {len(valid_words)}")
        print(f"去重后单词数: {len(unique_words)}")

        # 加载现有的Excel文件
        if os.path.exists(excel_path):
            wb = load_workbook(excel_path)
            ws = wb.active
            print(f"已加载现有Excel文件: {excel_path}")
        else:
            print(f"Excel文件 {excel_path} 不存在")
            return False

        # 清空A列第5行开始的内容
        for row in range(5, ws.max_row + 1):
            if ws[f'A{row}'].value:
                ws[f'A{row}'].value = None

        # 从A5单元格开始写入单词
        start_row = 5
        for i, word in enumerate(unique_words):
            ws[f'A{start_row + i}'] = word

        # 保存Excel文件
        wb.save(excel_path)

        print(f"成功提取并去重后得到{len(unique_words)}个有效单词")
        print(f"结果已保存到: {excel_path}")
        print(f"单词从A{start_row}单元格开始排列")

        # 显示前30个单词作为预览
        print("\n前30个单词预览:")
        for i, word in enumerate(unique_words[:30]):
            print(f"{i+1}. {word}")

        return True

    except Exception as e:
        print(f"处理文件时发生错误: {str(e)}")
        return False


def main():
    """主函数"""
    pdf_path = "pet/pet2.pdf"
    excel_path = "pet/yian.xlsx"

    print("开始处理PDF文件...")
    success = extract_words_from_pdf_to_excel(pdf_path, excel_path)

    if success:
        print("处理完成！")
    else:
        print("处理失败！")


if __name__ == "__main__":
    main()
