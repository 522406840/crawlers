'''
Author: fengzhi.pang
Date: 2025-09-02 15:35:37
LastEditors: fengzhi.pang
LastEditTime: 2025-09-02 15:57:48
FilePath: /practice_01/04.py
Description: 使用lxml库解析HTML
'''
import requests
import time
import random
from lxml import etree
from fake_useragent import UserAgent

class MaoyanSpider:
    def __init__(self):
        self.url = 'https://www.maoyan.com/board/4?offset={}'

    def get_html(self, url):
        response = requests.get(url=url, headers={'User-Agent': UserAgent().random})
        html = response.text
        self.parse_html(html)

    def parse_html(self, html):
        tree = etree.HTML(html)
        results = tree.xpath('//div[@class="movie-item-info"]')
        items = {}
        for result in results:
            title = result.xpath('./p[@class="name"]/a/text()')[0].strip()
            star = result.xpath('./p[@class="star"]/text()')[0].strip()
            release_time = result.xpath('./p[@class="releasetime"]/text()')[0]
            items['title'] = title
            items['star'] = star
            items['release_time'] = release_time
            print(items)

    def run(self):
        for i in range(1, 2):
            self.get_html(self.url.format(i))
            time.sleep(random.randint(1, 2))

if __name__ == '__main__':
    spider = MaoyanSpider()
    spider.run()