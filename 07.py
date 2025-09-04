'''
Author: fengzhi.pang
Date: 2025-09-03 13:48:46
LastEditors: fengzhi.pang
LastEditTime: 2025-09-03 14:10:43
FilePath: /practice_01/07.py
Description: pandas 教程
'''
import pandas as pd

data = {
    'sites': ['Google', 'Baidu', 'Runoob', 'Taobao', 'Wiki'],
    'number': [1, 2, 3, 4, 5]
}

df = pd.DataFrame(data)
# print(df)

series = pd.Series([1, 2, 3, 4, 5], name='A')
# print(series)

column_index = [1, 2, 3, 4, 5]
series = pd.Series([1,2,3,4,5], index=column_index, name='B')
# print(series)


data = [
    [65, "Journal of Personalized Medicine", "JPM", "jpm", "jpm"],
    [172, "Medicines", "Medicines", "medicines", "medicines"],
    [103, "Challenges", "Challenges", "challenges", "challe"],
]

df = pd.DataFrame(data, columns=['Rank', 'Title', 'Abbreviation', 'Web of Science', 'Scopus'])
print(df)
print(df.loc[[0,2], ['Title', 'Scopus']])
print(df.loc[0,'Title'], df.loc[2,'Scopus'])