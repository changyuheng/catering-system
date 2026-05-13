# 使用多阶段构建精简镜像层数
# 阶段1: 构建前端
FROM docker.1ms.run/library/node:18-alpine AS frontend-builder

WORKDIR /app/frontend

# 复制前端依赖文件
COPY repo/frontend/package.json ./

# 安装依赖并使用国内镜像源
RUN npm config set registry https://registry.npmmirror.com && \
    npm install

# 复制前端源代码
COPY repo/frontend/ ./

# 构建前端
RUN npm run build

# 阶段2: Python后端基础镜像
FROM docker.1ms.run/library/python:3.11-slim AS backend

WORKDIR /app/backend

# 复制后端依赖文件
COPY repo/backend/requirements.txt ./

# 安装Python依赖并使用国内镜像源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip install --no-cache-dir -r requirements.txt

# 复制后端源代码
COPY repo/backend/ ./

# 阶段3: 最终镜像
FROM docker.1ms.run/library/python:3.11-slim

WORKDIR /app

# 使用国内镜像源
RUN echo 'deb http://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm main contrib non-free' > /etc/apt/sources.list && \
    echo 'deb http://mirrors.tuna.tsinghua.edu.cn/debian-security/ bookworm-security main contrib non-free' >> /etc/apt/sources.list && \
    echo 'deb http://mirrors.tuna.tsinghua.edu.cn/debian/ bookworm-updates main contrib non-free' >> /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends \
    nginx \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# 复制Python依赖
COPY --from=backend /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=backend /usr/local/bin /usr/local/bin

# 复制后端代码
COPY --from=backend /app/backend /app/backend

# 复制前端构建产物
COPY --from=frontend-builder /app/frontend/dist /var/www/html

# 创建数据库目录
RUN mkdir -p /app/db /app/backend/uploads

# nginx配置
RUN echo 'server { \
    listen 80; \
    charset utf-8; \
    root /var/www/html; \
    index index.html; \
    location / { \
        try_files $uri $uri/ /index.html; \
    } \
    location /api { \
        proxy_pass http://127.0.0.1:8000; \
        proxy_set_header Host $host; \
        proxy_set_header X-Real-IP $remote_addr; \
    } \
    location /uploads { \
        proxy_pass http://127.0.0.1:8000; \
    } \
}' > /etc/nginx/sites-available/default

# supervisor配置
COPY repo/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# 暴露端口
EXPOSE 80

# 启动命令
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]