'''
Author: fengzhi.pang
Date: 2025-09-02 16:33:20
LastEditors: fengzhi.pang
LastEditTime: 2025-09-02 16:39:37
FilePath: /practice_01/05.py
Description: selenium教程
'''
from selenium import webdriver
import time

browser = webdriver.Chrome()
browser.get('https://mdpi.cn')
time.sleep(3)
browser.get('https://mdpi.cn/announcements')
time.sleep(2)
browser.back()
time.sleep(3)
browser.forward()
time.sleep(3)
browser.quit()
