'''从服务器下载图片'''

import os
import asyncio
import aiohttp
import requests
from typing import List, Dict, Any

# 从API获取文件列表
def get_api_file_list(
    project_id: str, 
    start_time: str, 
    end_time: str, 
    base_url: str = "http://10.0.20.101:32606/ai-need"
) -> List[str] | None:
    """调用API获取文件列表"""
    try:
        response = requests.get(
            base_url,
            params={
                "projectId": project_id,
                "startTime": start_time,
                "endTime": end_time
            },
            timeout=10
        )
        response.raise_for_status()
        
        result = response.json()
        if result.get("code") != 200 or "body" not in result:
            print(f"API返回异常: {result.get('message')}")
            return None
            
        return result["body"]
        
    except Exception as e:
        print(f"获取文件列表失败: {e}")
        return None

# 异步下载单个文件
async def download_file(session: aiohttp.ClientSession, url: str, output_path: str) -> None:
    """异步下载单个文件"""
    try:
        async with session.get(url) as response:
            if response.status == 200:
                with open(output_path, 'wb') as fd:
                    while True:
                        chunk = await response.content.read(1024)
                        if not chunk:
                            break
                        fd.write(chunk)
                print(f"下载成功: {url} -> {output_path}")
            else:
                print(f"下载失败: {url}, 状态码: {response.status}")
    except Exception as e:
        print(f"下载异常: {url}, 错误: {e}")

# 批量异步下载文件
async def download_files_concurrently(file_list: List[str], output_dir: str) -> None:
    """并发下载多个文件"""
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成完整URL和输出路径
    base_download_url = "http://10.0.20.105:9000"
    tasks = []
    
    async with aiohttp.ClientSession() as session:
        for file_path in file_list:
            # 构建完整URL和输出路径
            url = f"{base_download_url}/{file_path}"
            file_name = os.path.basename(file_path)
            output_path = os.path.join(output_dir, file_name)
            
            # 添加下载任务
            tasks.append(download_file(session, url, output_path))
        
        # 并发执行所有下载任务（限制最大并发数为10）
        semaphore = asyncio.Semaphore(10)  # 限制最大并发数
        async def sem_task(task):
            async with semaphore:
                return await task
                
        await asyncio.gather(*[sem_task(task) for task in tasks])

# 主函数
def main(project_id: str, start_time: str, end_time: str, output_dir: str) -> None:
    """主函数：获取文件列表并异步下载"""
    # 获取文件列表
    file_list = get_api_file_list(project_id, start_time, end_time)
    if not file_list:
        print("未获取到文件列表")
        return
        
    print(f"获取到 {len(file_list)} 个文件")
    
    # 异步下载文件
    asyncio.run(download_files_concurrently(file_list, output_dir))
    print("所有文件下载完成")

# 示例调用
if __name__ == "__main__":

    # 1735979080567959778	预制场安全巡检
    # 1610084663534485675	增城
    # 2267754543930581149	宁波翼新
    # 2279312644903067804	大连金州湾国际机场
    # 2321437833213288664	深高速项目

    project_id = "1735979080567959778"  
    start_time = "2025-06-04 00:00:00"
    end_time = "2025-06-04 23:59:59"
    output_dir = "./downloaded_files"
    main(
        project_id=project_id,
        start_time=start_time,
        end_time=end_time,
        output_dir=output_dir,   
    )