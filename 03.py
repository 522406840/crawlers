'''
Author: fengzhi.pang
Date: 2025-09-02 14:26:05
LastEditors: fengzhi.pang
LastEditTime: 2025-09-02 14:52:05
FilePath: /practice_01/03.py
Description: 
    使用requests库爬取图片, requests库可以配置 1. 验证ssl 2. 代理池 3. auth认证 4. 超时时间 5. 请求头 6. 请求参数
'''
import requests
from fake_useragent import UserAgent
import re
import time
import random

class ImageSpider:
    def __init__(self):
        self.url = 'https://mdpi.cn/announcements'

    def get_html(self, params):
        response = requests.get(url=self.url, headers={'User-Agent': UserAgent().random}, params=params)
        html = response.text
        self.parse_html(html)

    def parse_html(self, html):
        regx = r'<img alt class="aspect-video w-full rounded loaded" src="(.*?)">'
        pattern = re.compile(regx, re.S)
        results = pattern.findall(html)
        print(results)

    def run(self):
        for i in range(1, 3):
            self.get_html({'page': i})
            time.sleep(random.randint(1, 3))

if __name__ == '__main__':
    spider = ImageSpider()
    spider.run()