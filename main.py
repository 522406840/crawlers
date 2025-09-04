from urllib import  request

# 设置伪装的请求头, 也可以自行设置代理池或者fake-useragent三方模块进行设置随机代理, 防止一个代理多次请求被封杀IP
rq = request.Request(
    url="https://mdpi.com/",
    headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.12; rv:65.0) Gecko/20100101 Firefox/65.0"
    }
)
response = request.urlopen(rq);
html = response.read().decode('utf-8')
print(html)