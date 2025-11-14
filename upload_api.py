"""
FastAPI 文件上传服务 - 直接上传到 S3

配置说明：
- 所有配置都在此文件中，无需设置环境变量
- 请在此文件中填写您的 AWS 凭证（第 44-45 行）
- 请确保 AWS 凭证有访问 S3 存储桶的权限
"""
import os
import uuid
import logging
import tempfile
from pathlib import Path
from typing import Optional, Tuple
import boto3
from botocore.exceptions import ClientError
from botocore.config import Config
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import zipfile

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(title="文件上传服务", version="1.0.0")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# S3 配置 - 请在此处填写您的 AWS 凭证和配置
# ============================================================================
S3_BUCKET_NAME = "drass-documents-596696216446"
S3_REGION = "cn-north-1"

# AWS 凭证 - 已从 ~/.aws/credentials 读取
# AWS 凭证 - 从环境变量读取（安全方式）
# 请设置以下环境变量：
# export AWS_ACCESS_KEY_ID="your-access-key-id"
# export AWS_SECRET_ACCESS_KEY="your-secret-access-key"
# 或者在 ~/.aws/credentials 文件中配置
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")

# ============================================================================
# 文件上传配置
# ============================================================================
# 支持的文件格式
ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx', '.txt'}

# 文件大小限制
MIN_FILE_SIZE = 1024  # 最小文件大小：1KB
MAX_FILE_SIZE = 25 * 1024 * 1024  # 最大文件大小：25MB

# ============================================================================
# S3 客户端初始化
# ============================================================================
def get_s3_client():
    """
    获取 S3 客户端
    
    注意：如果 AWS_ACCESS_KEY_ID 或 AWS_SECRET_ACCESS_KEY 未配置（仍为默认值），
    将尝试从环境变量或 AWS 凭证文件读取（作为备用方案）
    """
    boto_config = Config(
        retries={
            'max_attempts': 3,
            'mode': 'adaptive'
        },
        connect_timeout=30,
        read_timeout=30
    )
    
    # 如果凭证未配置（仍为默认占位符），尝试从环境变量读取（备用方案）
    access_key = AWS_ACCESS_KEY_ID if AWS_ACCESS_KEY_ID != "YOUR_AWS_ACCESS_KEY_ID" else os.getenv("AWS_ACCESS_KEY_ID")
    secret_key = AWS_SECRET_ACCESS_KEY if AWS_SECRET_ACCESS_KEY != "YOUR_AWS_SECRET_ACCESS_KEY" else os.getenv("AWS_SECRET_ACCESS_KEY")
    
    # 如果仍然没有凭证，boto3 会尝试从 ~/.aws/credentials 读取
    if access_key and secret_key:
        session = boto3.Session(
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=S3_REGION
        )
    else:
        # 使用默认凭证链（环境变量 -> ~/.aws/credentials -> IAM 角色）
        session = boto3.Session(region_name=S3_REGION)
    
    return session.client('s3', config=boto_config)


def get_content_type(filename: str) -> str:
    """根据文件扩展名获取 Content-Type"""
    ext = Path(filename).suffix.lower()
    content_types = {
        '.pdf': 'application/pdf',
        '.doc': 'application/msword',
        '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        '.txt': 'text/plain'
    }
    return content_types.get(ext, 'application/octet-stream')


def validate_file(file: UploadFile) -> Tuple[bool, Optional[str]]:
    """
    验证文件
    
    Returns:
        (is_valid, error_message)
    """
    # 检查文件扩展名
    filename = file.filename or ''
    ext = Path(filename).suffix.lower()
    
    if ext not in ALLOWED_EXTENSIONS:
        return False, f'不支持的文件格式: {ext}。支持的格式: {", ".join(ALLOWED_EXTENSIONS)}'
    
    return True, None


def validate_file_content(file_path: str, filename: str) -> Tuple[bool, Optional[str]]:
    """
    验证文件内容
    
    Returns:
        (is_valid, error_message)
    """
    file_size = os.path.getsize(file_path)
    
    # 检查文件大小
    if file_size < MIN_FILE_SIZE:
        return False, f'文件过小（{file_size}字节），最小允许: {MIN_FILE_SIZE}字节'
    
    if file_size > MAX_FILE_SIZE:
        return False, f'文件过大（{file_size}字节），最大允许: {MAX_FILE_SIZE}字节'
    
    # 验证 .docx 文件格式（本质上是 ZIP 文件）
    if filename.lower().endswith('.docx'):
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                if 'word/document.xml' not in file_list:
                    return False, '文件不是有效的Word文档格式'
        except zipfile.BadZipFile:
            return False, '文件不是有效的Word文档格式（.docx文件本质上是ZIP格式）'
        except Exception as e:
            logger.warning(f"Word文档验证异常: {e}")
    
    return True, None


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    上传文件到 S3
    
    Args:
        file: 上传的文件
        
    Returns:
        JSON 响应，包含 doc_id 和保存路径
    """
    try:
        # 验证文件格式
        is_valid, error_msg = validate_file(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # 生成文档ID
        doc_id = str(uuid.uuid4())
        filename = file.filename or 'upload'
        ext = Path(filename).suffix
        object_key = f"{doc_id}/original{ext}"
        
        # 保存到临时文件
        temp_file = None
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
                temp_path = temp_file.name
                
                # 读取并保存文件内容
                content = await file.read()
                temp_file.write(content)
                temp_file.flush()
            
            # 验证文件内容
            is_valid, error_msg = validate_file_content(temp_path, filename)
            if not is_valid:
                os.unlink(temp_path)
                raise HTTPException(status_code=400, detail=error_msg)
            
            # 上传到 S3
            s3_client = get_s3_client()
            content_type = get_content_type(filename)
            
            try:
                with open(temp_path, 'rb') as f:
                    s3_client.upload_fileobj(
                        f,
                        S3_BUCKET_NAME,
                        object_key,
                        ExtraArgs={
                            'ContentType': content_type,
                            'Metadata': {
                                'doc_id': doc_id,
                                'original_filename': filename
                            }
                        }
                    )
                
                logger.info(f"文件已上传到S3: {object_key}")
                
                # 生成 S3 URL
                s3_url = f"https://{S3_BUCKET_NAME}.s3.{S3_REGION}.amazonaws.com.cn/{object_key}"
                
                return JSONResponse(
                    status_code=200,
                    content={
                        'success': True,
                        'doc_id': doc_id,
                        'saved_path': object_key,
                        's3_url': s3_url,
                        'filename': filename,
                        'file_size': os.path.getsize(temp_path)
                    }
                )
                
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                logger.error(f"S3上传失败: {error_code} - {e}")
                raise HTTPException(
                    status_code=500,
                    detail=f'上传到S3失败: {error_code} - {str(e)}'
                )
            except Exception as e:
                logger.error(f"上传异常: {e}", exc_info=True)
                raise HTTPException(status_code=500, detail=f'上传失败: {str(e)}')
            
        finally:
            # 清理临时文件
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except Exception as e:
                    logger.warning(f"删除临时文件失败: {e}")
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f'服务器错误: {str(e)}')


@app.get("/api/health")
async def health_check():
    """健康检查"""
    try:
        # 检查 S3 连接
        s3_client = get_s3_client()
        s3_client.head_bucket(Bucket=S3_BUCKET_NAME)
        
        return JSONResponse(
            status_code=200,
            content={
                'status': 'ok',
                's3_bucket': S3_BUCKET_NAME,
                's3_region': S3_REGION,
                's3_connected': True
            }
        )
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        return JSONResponse(
            status_code=200,
            content={
                'status': 'error',
                's3_bucket': S3_BUCKET_NAME,
                's3_region': S3_REGION,
                's3_connected': False,
                'error': str(e)
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5002)

