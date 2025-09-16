FROM python:3.8

WORKDIR /app

ADD . /app

COPY requirements.txt ./
RUN /usr/local/bin/python -m pip install --upgrade pip
RUN pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

EXPOSE 5555

CMD ["python", "main.py"]