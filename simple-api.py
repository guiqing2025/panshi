#!/usr/bin/env python3
"""
简单的DRASS API服务器
"""
import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time

class DRASSAPIHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        """处理GET请求"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        # 设置CORS头
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        if path == '/health':
            response = {
                "status": "healthy",
                "service": "DRASS API",
                "version": "1.0.0",
                "timestamp": time.time()
            }
        elif path == '/api/documents':
            response = {
                "documents": [
                    {
                        "id": "1",
                        "name": "示例文档1",
                        "type": "PDF",
                        "size": "2.5MB",
                        "uploaded_at": "2025-10-11T19:30:00Z"
                    },
                    {
                        "id": "2", 
                        "name": "示例文档2",
                        "type": "DOCX",
                        "size": "1.8MB",
                        "uploaded_at": "2025-10-11T19:25:00Z"
                    }
                ],
                "total": 2,
                "message": "API is working"
            }
        elif path == '/':
            response = {
                "message": "DRASS API is running",
                "version": "1.0.0",
                "endpoints": {
                    "health": "/health",
                    "documents": "/api/documents"
                }
            }
        else:
            response = {
                "error": "Not Found",
                "message": f"Path {path} not found",
                "available_paths": ["/", "/health", "/api/documents"]
            }
        
        self.wfile.write(json.dumps(response, ensure_ascii=False, indent=2).encode('utf-8'))
    
    def do_OPTIONS(self):
        """处理OPTIONS请求（CORS预检）"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def run_server():
    """启动HTTP服务器"""
    port = int(os.getenv('PORT', 8000))
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, DRASSAPIHandler)
    
    print(f"🚀 DRASS API服务器启动在端口 {port}")
    print(f"📡 健康检查: http://0.0.0.0:{port}/health")
    print(f"📄 文档API: http://0.0.0.0:{port}/api/documents")
    print(f"🏠 根路径: http://0.0.0.0:{port}/")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 服务器停止")
        httpd.shutdown()

if __name__ == '__main__':
    run_server()
