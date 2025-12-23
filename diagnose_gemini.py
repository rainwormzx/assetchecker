"""
Gemini API 模型可用性测试工具
"""
import requests
import json
import sys

def test_model(api_key, model_name):
    """测试特定模型是否可用"""
    print(f"Testing model: {model_name} ...", end=" ", flush=True)
    
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
    
    payload = {
        "contents": [{
            "parts": [{
                "text": "Hello"
            }]
        }]
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            print("✅ OK")
            return True
        else:
            print(f"❌ Failed ({response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def list_available_models(api_key):
    """列出所有可用模型"""
    print("\n📋 正在查询可用模型列表...")
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', [])
            print(f"发现 {len(models)} 个模型:")
            for m in models:
                name = m.get('name', '').replace('models/', '')
                methods = m.get('supportedGenerationMethods', [])
                if 'generateContent' in methods:
                    print(f"  - {name}")
            return [m.get('name', '').replace('models/', '') for m in models]
        else:
            print(f"❌ 无法获取模型列表: {response.status_code}")
            try:
                print(response.json())
            except:
                print(response.text)
            return []
    except Exception as e:
        print(f"❌ 连接错误: {e}")
        return []

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法: python diagnose_gemini.py YOUR_API_KEY")
        sys.exit(1)
        
    api_key = sys.argv[1]
    
    print("============================================================")
    print("  Gemini API 诊断工具")
    print("============================================================")
    
    # 1. 尝试列出模型
    available_models = list_available_models(api_key)
    
    # 2. 如果列表失败，尝试常见模型
    if not available_models:
        print("\n⚠️ 无法获取列表，尝试常见模型盲测:")
        candidates = [
            "gemini-1.5-flash",
            "gemini-1.5-flash-001",
            "gemini-1.5-flash-latest",
            "gemini-1.5-pro",
            "gemini-1.5-pro-001",
            "gemini-1.0-pro",
            "gemini-pro"
        ]
    else:
        print("\n🧪 测试可用模型:")
        candidates = available_models

    working_model = None
    for model in candidates:
        # 过滤掉一些显然不适合的模型
        if 'embedding' in model: continue
        
        if test_model(api_key, model):
            working_model = model
            break
            
    print("\n============================================================")
    if working_model:
        print(f"🎉 推荐使用的模型: {working_model}")
        print(f"请在 index.html 中将 'gemini-1.5-flash' 替换为 '{working_model}'")
    else:
        print("❌ 没有找到可用的模型。请检查API Key是否正确，或是否启用了Google AI Studio服务。")
