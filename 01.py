from urllib import request, parse
import time
import random
from fake_useragent import UserAgent


class ForumSpider(object):
    def __init__(self):
        self.url = "https://mdpi.cn/announcements?{}"

    def get_html(self, url):
        ua = UserAgent()
        req = request.Request(url, headers={'User-agent': ua.random})
        res = request.urlopen(req)
        html = res.read().decode('utf-8')
        return html

    def save_html(self, filename, html):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)

    def run(self):
        begin = int(input('起始页:'))
        stop = int(input('终止页:'))
        for page in range(begin, stop):
            params = {
                'page': str(page),
            }
            params = parse.urlencode(params)
            url = self.url.format(params)
            html = self.get_html(url)
            filename = '{}.html'.format(page)
            self.save_html(filename, html)
            print('第%d页抓取成功' % page)
            time.sleep(random.randint(1, 2))


if __name__ == '__main__':
    start = time.time()
    spider = ForumSpider()
    spider.run()
    end = time.time()
    print('一共用时:%.2f' % (end - start))
