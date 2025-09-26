import re
import json
import pandas as pd

# 定义校验函数
def validate_columns(row, columns):
    for col, subcols in columns.items():
        x_col = subcols['x']
        y_col = subcols['y']
        if pd.isnull(row[x_col]) or pd.isnull(row[y_col]):
            continue
        if row[x_col] == 1 and row[y_col] == '[]':
            return False
        elif row[x_col] == 0 and row[y_col] != '[]':
            return False
    return True

def detect_columns(df, exclude_prefix):
    columns = df.columns
    pattern = re.compile(r'(.+?)-(\d+)_(x|y)')
    detected = {}
    for col in columns:
        match = pattern.match(col)
        if match:
            base = match.group(1) + '-' + match.group(2)
            if match.group(1) in exclude_prefix:
                continue
            if base not in detected:
                detected[base] = {'x': None, 'y': None}
            if match.group(3) == 'x':
                detected[base]['x'] = col
            else:
                detected[base]['y'] = col
    return detected


dict_target = {
    "TE-1": "反思文本是否存在基本认知和观点上的错误",
    "TE-2": "语言运用的规范性上，是否存在比如语法、字词、标点符号等的差错情况",
    "TE-3": "反思文本的整体的逻辑性上，表达是否符合流程，是否便于阅读和理解",
    "TE-4": "核心观点是否表述清晰",
    "TE-5": "文本的整体篇幅是否恰当",
    "TE-6": "反思文本是否能够引发阅读兴趣",
    "TE-7": "反思文本是否能够发人深省",
    "PA-1": "教师是否通过反思找到了自己的问题",
    "PA-2": "教师找到的问题是否是准确合理和有价值的，比如关注到了课堂教学中学生存在的困惑、教学设计的不足、教学内容的合理性、教学方法的适宜性、教学评价等",
    "PA-3": "在反思文本中教师是否清晰地表达了所找到的问题；",
    "PA-4": "反思者是否对问题进行了必要的分析；",
    "PA-5": "关于对问题的分析，反思是浅层次的，还是触及到了问题的本质",
    "PA-6": "反思者是否对解决问题的可行性方向和举措进行了思考",
    "CT-1": "反思者对于问题反思的视角是单一的还是多元（从教师、教学、学生、环境、文化、技术、人际关系、伦理道德等不同维度进行问题分析和反思，3点以上）",
    "CT-2": "反思者是否做到不仅仅关注教学和问题本身",
    "CT-3": "反思者能否将具体的问题置于学科教学的整体系统中进行反思",
    "CT-4": "反思者是否体现出了一种整体性分析和改进的思维",
    "CG-1": "教学反思是否是就事论事或者只关注具体的教学问题的",
    "CG-2": "反思者有没有从具体的问题中反思自身专业发展的薄弱环节",
    "CG-3": "反思者有没有建构起教学反思和自身专业发展之间的逻辑关联，并表现出积极的专业成长态度",
    "CG-4": "反思者能否从专业发展的角度结合教学反思提出具体的成长路径和发展方向"
}

# 维度及其中文描述
dimensions = {
    "TE": "文本表达",
    "PA": "问题意识",
    "CT": "综合思维",
    "CG": "持续成长"
}

def get_max_score(row, dimension):
    max_score = 0
    while f"{dimension}-{max_score + 1}_y" in row:
        max_score += 1
    return max_score

def format_assistant_text(row, dimension, max_score):
    sentences = []
    for i in range(1, max_score + 1):
        col_name = f"{dimension}-{i}_y"
        if col_name in row and not pd.isna(row[col_name]):
            if isinstance(row[col_name], str) and row[col_name].startswith('[') and row[col_name].endswith(']'):
                # 处理列表字符串
                sentence_list = eval(row[col_name])
                if sentence_list:
                    sentence = "\n".join(sentence_list)
                else:
                    sentence = "未发现明显对应句子，我将综合全文进行准确评估"
            sentences.append(f"{dimension}-{i}:{sentence}")
    return "\n".join(sentences)


def prompt_text(id, S_text, row):
    conversations = []

    first_user_text = f"<原文>{S_text}</原文>"

    for dim, desc in dimensions.items():
        if dim == "TE":
            continue
        max_score = get_max_score(row, dim)
        score_guide = f"{desc}：" + "\n".join(
            [f"{key}: {dict_target[key]}" for key in dict_target if key.startswith(dim)])

        if first_user_text:
            user_text_1 = f"{first_user_text}\n<评分标准>{score_guide}</评分标准>\n请你严格依从评分标准从原文中尽力寻找观察点对应的句子！"
        else:
            user_text_1 = f"<评分标准>{score_guide}</评分标准>\n请你严格依从评分标准从原文中寻找观察点对应的句子！"

        assistant_text = format_assistant_text(row, dim, max_score)
        user_text_2 = f"请根据你上面找到的观察点对应的句子，为{desc}维度评分！注意分数范围为0到{max_score}！！！"
        assistant_score = row[dim]

        conversations.append({"from": "user", "value": user_text_1})
        conversations.append({"from": "assistant", "value": assistant_text})
        conversations.append({"from": "user", "value": user_text_2})
        conversations.append({"from": "assistant", "value": f"{desc}维度得分为：{assistant_score}"})

        # 清除原文部分，后续 user 消息不再包含
        first_user_text = ""

    # 特殊处理文本表达维度（TE）
    max_score_te = get_max_score(row, "TE")
    score_guide_te = f"文本表达：" + "\n".join(
        [f"{key}: {dict_target[key]}" for key in dict_target if key.startswith("TE")])
    user_text_te_1 = f"<评分标准>{score_guide_te}</评分标准>\n请你严格依从评分标准为原文评分！分数范围为0到{max_score_te}"
    assistant_score_te = row["TE"]

    conversations.append({"from": "user", "value": user_text_te_1})
    conversations.append({"from": "assistant", "value": f"文本表达维度得分为：{assistant_score_te}"})

    json_elemental = {
        "id": f"{id}",
        "conversations": conversations
    }

    return json_elemental

def process_file(input_file, output_file):
    train_df = pd.read_csv(input_file)
    text_df = pd.read_csv('../../raw_data/1-1820（对应文本）.csv')
    merged_df = train_df.merge(text_df, on='数据编号', how='left')
    dataset = []

    for index, row in merged_df.iterrows():
        S_text = row['text']
        text_num = index + 1
        prompt = prompt_text(text_num, S_text, row)
        dataset.append(prompt)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    process_file('../csv/test.csv', 'trait-focused_multi_turnTemplate/test_text.json')