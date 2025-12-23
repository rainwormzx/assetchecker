"""
Gemini API 测试工具 - 验证API Key和连接
"""
import requests
import json
import sys

def test_gemini_api(api_key):
    """测试Gemini API是否可用"""
    print("🧪 测试Gemini API连接...")
    print(f"API Key: {api_key[:10]}...{api_key[-5:]}")
    print()
    
    # 使用简单的文本测试
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    
    payload = {
        "contents": [{
            "parts": [{
                "text": "请回答数字: 1+1=?"
            }]
        }]
    }
    
    try:
        print("📡 发送请求...")
        response = requests.post(url, json=payload, timeout=10)
        
        print(f"状态码: {response.status_code}")
        print()
        
        if response.status_code == 200:
            data = response.json()
            answer = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            print("✅ API连接成功!")
            print(f"测试响应: {answer}")
            print()
            print("🎉 你的API Key可以正常使用！")
            return True
            
        elif response.status_code == 400:
            print("❌ 请求格式错误")
            error_data = response.json()
            print(f"错误详情: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
            
        elif response.status_code == 403:
            print("❌ API Key无效或权限不足")
            print("\n可能原因:")
            print("1. API Key输入错误")
            print("2. API Key已过期")
            print("3. API未启用")
            print("\n解决方案:")
            print("1. 访问 https://aistudio.google.com/app/apikey")
            print("2. 重新创建一个新的API Key")
            print("3. 确认API Key已启用Gemini API服务")
            
        elif response.status_code == 429:
            print("❌ 请求频率超限")
            print("请稍后再试")
            
        else:
            print(f"❌ 未知错误: {response.status_code}")
            print(f"响应内容: {response.text[:500]}")
            
        return False
        
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
        print("请检查网络连接")
        return False
        
    except requests.exceptions.ConnectionError:
        print("❌ 网络连接失败")
        print("\n可能原因:")
        print("1. 无法访问Google服务")
        print("2. 网络代理设置问题")
        print("3. 防火墙拦截")
        return False
        
    except Exception as e:
        print(f"❌ 发生错误: {str(e)}")
        return False

def main():
    print("="*60)
    print("  Gemini API 测试工具")
    print("="*60)
    print()
    
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
    else:
        print("请输入你的Gemini API Key:")
        print("(格式: AIza...)")
        api_key = input("> ").strip()
    
    if not api_key:
        print("❌ API Key不能为空")
        sys.exit(1)
    
    if not api_key.startswith('AIza'):
        print("⚠️  警告: API Key通常以 'AIza' 开头")
        print("请确认是否输入正确")
        print()
    
    success = test_gemini_api(api_key)
    
    print()
    print("="*60)
    
    if success:
        print("✅ 测试完成 - API可用")
        print()
        print("📝 下一步:")
        print("  1. 复制你的API Key")
        print("  2. 在浏览器打开 http://localhost:5000")
        print("  3. 点击'盘点'菜单")
        print("  4. 粘贴API Key到输入框")
        print("  5. 上传照片开始识别")
    else:
        print("❌ 测试失败 - API无法使用")
        print()
        print("💡 临时方案:")
        print("  在盘点页面启用'测试模式'")
        print("  可以手动输入资产编号进行盘点")
    
    print("="*60)

if __name__ == '__main__':
    main()
