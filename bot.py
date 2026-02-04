from github import Github
import requests
import os
import json
from datetime import datetime, timedelta, timezone

def calculate_scores():
    # 1. 설정
    gh_token = os.environ.get("GH_TOKEN")
    g = Github(gh_token)

    # 한국 시간(KST) 설정
    KST = timezone(timedelta(hours=9))
    now_kst = datetime.now(KST)
    
    # 2. 날짜 계산 (지난주 목요일 오후 5시 찾기)
    today_weekday = now_kst.weekday()
    target_weekday = 3 # 목요일
    
    days_diff = (today_weekday - target_weekday) % 7
    if days_diff == 0:
        days_diff = 7

    last_thursday = now_kst - timedelta(days=days_diff)
    start_date_kst = last_thursday.replace(hour=16, minute=50, second=0, microsecond=0) # 4시 50분으로 변경
    
    print(f"🕒 집계 기준: {start_date_kst.strftime('%Y-%m-%d %H:%M')} (KST) ~ 현재")
    
    team_members = [
        {"name": "강수아", "owner": "sua00", "repo": "coding-test"},
        {"name": "고수민", "owner": "suminkoh", "repo": "github.com-suminkoh-new"},
        {"name": "문석빈", "owner": "seokbeen0109", "repo": "Baekjoon-Python"},
        {"name": "최하은", "owner": "cheuneun", "repo": "coding_test"},
        {"name": "현소영", "owner": "thdudgus", "repo": "Algorithms"},
    ]
    
    today_str = now_kst.strftime("%m/%d")
    report_text = f"📢 [{today_str}] 스터디 점수 집계\n━━━━━━━━━━━━━━\n"
    
    for member in team_members:
        name = member["name"]
        owner = member["owner"]
        repo_name = member["repo"]
        
        score = 0
        p_count = 0 
        
        try:
            user = g.get_user(owner)
            repo = user.get_repo(repo_name) 
            
            # [수정] 위에서 계산한 정확한 날짜(start_date_kst)를 사용
            commits = repo.get_commits(since=start_date_kst)
            
            for commit in commits:
                msg = commit.commit.message
                
                if "Gold" in msg or "level 3" in msg:
                    score += 5
                    p_count += 1
                elif "Silver" in msg or "level 2" in msg:
                    score += 3
                    p_count += 1
                elif "Bronze" in msg or "level 1" in msg:
                    score += 2
                    p_count += 1
                
                
            status = "Pass ✅" if score >= 9 else "Fail ❌"
            report_text += f"{name}: {score}점 ({status}) / 총 {p_count}문제\n"
            
        except Exception as e:
            print(f"❌ Error ({name}): {e}") 
            report_text += f"{name}: 조회 실패 ⚠️ (로그 확인)\n"

    # 3. 노션 댓글 전송
    post_notion_comment(report_text)

def post_notion_comment(content):
    token = os.environ.get("NOTION_KEY")
    page_id = os.environ.get("NOTION_PAGE_ID")
    
    url = "https://api.notion.com/v1/comments"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }
    
    data = {
        "parent": {"page_id": page_id},
        "rich_text": [{"text": {"content": content}}]
    }
    
    response = requests.post(url, headers=headers, data=json.dumps(data))
    
    if response.status_code == 200:
        print("✅ 노션 댓글 등록 성공!")
    else:
        print(f"❌ 전송 실패: {response.text}")

if __name__ == "__main__":
    calculate_scores()
