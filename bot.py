from github import Github
import requests
import os
import json
from datetime import datetime, timedelta, timezone

def calculate_scores():
    # 1. 설정
    gh_token = os.environ.get("GH_TOKEN")
    g = Github(gh_token)

    KST = timezone(timedelta(hours=9))
    now_kst = datetime.now(KST)
    
    # 2. 날짜 계산: '가장 최근에 지나간 목요일' 찾기
    # weekday(): 월=0, 화=1, 수=2, 목=3 ...
    today_weekday = now_kst.weekday()
    target_weekday = 3 # 목요일
    
    # 오늘이 목요일(3)이면 0일 전, 금요일(4)이면 1일 전... 
    days_diff = (today_weekday - target_weekday) % 7
    
    # 만약 오늘이 딱 목요일인데, 아직 오후 5시 전이라면? -> 저번주 목요일을 봐야 함
    # 혹은 오늘이 목요일이고 오후 5시 지났으면? -> 일주일마다 하는 스터디 특성 고려 -> 실행 시점이 목요일이면 지난주 목요일로 설정
    if days_diff == 0:
        days_diff = 7

    last_thursday = now_kst - timedelta(days=days_diff)
    
    # 시간 설정: 오후 5시(17:00:00)로 강제 고정
    start_date_kst = last_thursday.replace(hour=17, minute=0, second=0, microsecond=0)
    print(f"🕒 집계 기준: {start_date_kst.strftime('%Y-%m-%d %H:%M')} (KST) ~ 현재")
    
    # 팀원 설정 (기존 그대로 유지)
    team_members = [
        {"name": "강수아", "owner": "sua00", "repo": "coding-test"},
        {"name": "고수민", "owner": "suminkoh", "repo": "github.com-suminkoh-new"},
        {"name": "문석빈", "owner": "seokbeen0109", "repo": "Baekjoon-Python"},
        {"name": "최하은", "owner": "cheuneun", "repo": "coding_test"},
        {"name": "현소영", "owner": "thdudgus", "repo": "Algorithms"},
    ]
    
    today_str = datetime.now().strftime("%m/%d")
    report_text = f"📢 [{today_str}] 스터디 점수 집계\n━━━━━━━━━━━━━━\n"
    
    one_week_ago = datetime.now() - timedelta(days=7)
    
    for member in team_members:
        name = member["name"]
        owner = member["owner"]
        repo_name = member["repo"]
        
        score = 0
        p_count = 0
        try:
            user = g.get_user(owner)
            repo = user.get_repo(repo_name) 
            commits = repo.get_commits(since=one_week_ago)
            
            for commit in commits:
                msg = commit.commit.message
                if "Gold" or "level 3" in msg: score += 5
                elif "Silver" or "level 2"  in msg: score += 3
                elif "Bronze" or "level 1"  in msg: score += 2
                count += 1
                
            status = "Pass ✅" if score >= 9 else "Fail ❌"
            report_text += f"{name}: {score}점 ({status})\n"
            report_text += f"총 문제 개수: {p_count}개\n"
            
        except Exception:
            report_text += f"{name}: 조회 실패 ⚠️\n"

    # 3. 노션 댓글 전송 함수 호출
    post_notion_comment(report_text)

def post_notion_comment(content):
    token = os.environ.get("NOTION_KEY")      # 노션 시크릿 키
    page_id = os.environ.get("NOTION_PAGE_ID") # 노션 페이지 ID
    
    url = "https://api.notion.com/v1/comments"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28" # API 버전 명시 필수
    }
    
    # 노션 API 데이터 구조
    data = {
        "parent": {"page_id": page_id},
        "rich_text": [
            {
                "text": {
                    "content": content
                }
            }
        ]
    }
    
    response = requests.post(url, headers=headers, data=json.dumps(data))
    
    if response.status_code == 200:
        print("✅ 노션 댓글 등록 성공!")
    else:
        print(f"❌ 실패: {response.text}")

if __name__ == "__main__":
    calculate_scores()