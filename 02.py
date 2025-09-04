'''
Author: fengzhi.pang
Date: 2025-09-02 10:00:20
LastEditors: fengzhi.pang
LastEditTime: 2025-09-02 14:25:59
FilePath: /practice_01/02.py
Description:  爬取mdpi.cn网站的公告信息,并且将数据存入mysql数据库
'''
from urllib import request
import re
import csv
import time
import random
from fake_useragent import UserAgent
import pymysql

class MdpiSpider:
    def __init__(self):
        self.url = 'https://mdpi.cn/announcements?page={}'
        self.db = pymysql.connect(
            host='localhost',
            user='root',
            password='pfz520608sxm',
            database='crawler'
        )
        self.cursor = self.db.cursor()

    def get_html(self, url):
        headers = {"User-Agent": UserAgent().random}
        req = request.Request(url, headers=headers)
        res = request.urlopen(req)
        html = res.read().decode('utf-8')
        self.parse_html(html)

    def parse_html(self, html):
        re_bds = r'<div class="line-clamp-2 text-\[22px\] font-medium leading-\[33px\] text-color-default max-md:text-xl max-md:font-normal md:max-h-\[66px\]">(.*?)</div>'
        pattern = re.compile(re_bds, re.S)
        r_list = pattern.findall(html)
        self.save_html(r_list)

    def save_html(self, r_list):
        l = []
        for r in r_list:
            name = r.strip()
            l.append(name)
        try:
            self.cursor.executemany(
                "INSERT INTO mdpi_announcements (name) VALUES (%s)",
                [(name,) for name in l]
            )
            self.db.commit()
        except Exception as e:
            print(e)
            self.db.rollback()

    def run(self):
        for offset in range(1, 3):
            url = self.url.format(offset)
            self.get_html(url)
            time.sleep(random.randint(1, 3))
        
        self.cursor.close()
        self.db.close()


if __name__ == '__main__':
    try :
        spider = MdpiSpider()
        spider.run()
    except Exception as e:
        print(e)