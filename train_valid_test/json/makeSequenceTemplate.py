import pandas as pd
import json

data= pd.read_csv('../csv/test.csv')
# print(data)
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

dimensions = ["TE", "PA", "CT", "CG"]
descriptions = []
for dim in dimensions:
    items = "\n".join([desc for key, desc in dict_target.items() if key.startswith(dim)])
    description = f"{dim}:\n{items}"
    descriptions.append(description)
# print(descriptions)

def prompt_text(id, S_text,score_guilde,te_score, pa_score, ct_score, cg_score):
    text_ask = f"""作为一名教师专家，您的职责是评估由见习教师写的教师反思并从多个维度进行打分。
    各维度的评分观察点：
    '''{score_guilde}'''
    原文：
    '''{S_text}'''

    请您严格遵从下列提供的各维度的评分观察点对提供的教师反思文章进行各维度的评估，并给出各维度的得分。

    """
    text_answer = f"""文本表达TE：{te_score}，问题意识PA：{pa_score}，综合思维CT：{ct_score}，持续成长CG：{cg_score}
        """
    json_elemental = {
        "id": f"{id}",
        "conversations": [
            {
                "from": "user",
                "value": f"{text_ask}"
            },
            {
                "from": "assistant",
                "value": f"{text_answer}"
            }
        ]
    }
    return json_elemental


dataset=[]
def csv2json_single():
    for index, row in data.iterrows():
        S_text = row['text']
        text_num = index+1
        score_guilde = "\n\n".join(descriptions)
        te_score = row['TE']
        pa_score = row['PA']
        ct_score = row['CT']
        cg_score = row['CG']
        prompt = prompt_text(text_num, S_text,score_guilde,te_score, pa_score, ct_score, cg_score)
        dataset.append(prompt)

csv2json_single()
# print(dataset)
with open('./sequenceTemplate/test.json', 'w', encoding='utf-8') as f:
    json.dump(dataset, f, indent=4, ensure_ascii=False)