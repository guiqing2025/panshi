#!/bin/sh

# 获取API_BASE_URL环境变量，如果没有则使用默认值
API_BASE_URL=${API_BASE_URL:-"http://54.223.248.95:8000"}

echo "=== DRASS Frontend Container Starting ==="
echo "Timestamp: $(date)"
echo "Container ID: $(hostname)"
echo "API_BASE_URL: $API_BASE_URL"
echo "Nginx version: $(nginx -v 2>&1)"
echo "Working directory: $(pwd)"
echo "Files in /usr/share/nginx/html:"
ls -la /usr/share/nginx/html/

# 动态生成Nginx配置文件
echo "Generating Nginx configuration with API_BASE_URL: $API_BASE_URL"
cat > /etc/nginx/conf.d/default.conf << EOF
server {
    listen 80;
    server_name localhost;
    
    # 增加详细日志
    access_log /var/log/nginx/access.log;
    error_log /var/log/nginx/error.log debug;
    
    # 根路径
    location / {
        root /usr/share/nginx/html;
        index index.html index.htm;
        try_files \$uri \$uri/ /index.html;
        
        # 增加CORS支持
        add_header 'Access-Control-Allow-Origin' '*' always;
        add_header 'Access-Control-Allow-Methods' 'GET, POST, OPTIONS' always;
        add_header 'Access-Control-Allow-Headers' 'DNT,User-Agent,X-Requested-With,If-Modified-Since,Cache-Control,Content-Type,Range' always;
    }
    
    # 健康检查端点
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
    
    # API代理到后端服务
    location /api/ {
        proxy_pass ${API_BASE_URL}/api/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }
}
EOF

echo "Generated Nginx configuration:"
cat /etc/nginx/conf.d/default.conf

echo "=== Testing Nginx Configuration ==="
nginx -t

if [ $? -eq 0 ]; then
    echo "Nginx configuration test passed"
    echo "=== Starting Nginx ==="
    exec nginx -g "daemon off;"
else
    echo "Nginx configuration test failed"
    exit 1
fi

