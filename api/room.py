import os, json, time, secrets, random, io, re
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import qrcode
import qrcode.image.svg
# Question data embedded in the function; no filesystem dependency in deployment.
QUESTIONS = [{'id': 1, 'cat': '가족', 'level': 1, 'q': '가족과 함께 먹으면 가장 맛있는 음식은?'}, {'id': 2, 'cat': '가족', 'level': 1, 'q': '우리 집에서 가장 인기 있는 배달 음식은?'}, {'id': 3, 'cat': '가족', 'level': 1, 'q': '어릴 때 집에서 즐겨 보던 TV 프로그램은?'}, {'id': 4, 'cat': '가족', 'level': 1, 'q': '가족끼리 가볍게 나들이를 간다면 어디가 좋을까요?'}, {'id': 5, 'cat': '가족', 'level': 1, 'q': '명절에 가장 기다려지는 음식은?'}, {'id': 6, 'cat': '가족', 'level': 1, 'q': '어릴 때 집에서 자주 듣던 노래는?'}, {'id': 7, 'cat': '가족', 'level': 1, 'q': '가족끼리 즐겨 하는 놀이나 게임은?'}, {'id': 8, 'cat': '가족', 'level': 1, 'q': '가족과 찍은 사진 중 재미있는 사진은?'}, {'id': 9, 'cat': '가족', 'level': 1, 'q': '우리 집에서 가장 편안한 자리는?'}, {'id': 10, 'cat': '가족', 'level': 1, 'q': '가족에게 추천하고 싶은 영화는?'}, {'id': 11, 'cat': '가족', 'level': 1, 'q': '어린 시절 가장 아끼던 장난감은?'}, {'id': 12, 'cat': '가족', 'level': 1, 'q': '집에 돌아왔을 때 가장 먼저 하는 행동은?'}, {'id': 13, 'cat': '가족', 'level': 1, 'q': '가족과 함께 키우고 싶은 반려동물은?'}, {'id': 14, 'cat': '가족', 'level': 1, 'q': '가족에게 선물하고 싶은 작은 물건은?'}, {'id': 15, 'cat': '가족', 'level': 1, 'q': '가족과 같이 해보고 싶은 운동은?'}, {'id': 16, 'cat': '가족', 'level': 1, 'q': '어릴 때 가족과 자주 가던 식당은?'}, {'id': 17, 'cat': '가족', 'level': 1, 'q': '가족끼리 하루 여행을 간다면 어디로 갈까요?'}, {'id': 18, 'cat': '가족', 'level': 1, 'q': '가족끼리 모이면 꼭 먹게 되는 음식은?'}, {'id': 19, 'cat': '가족', 'level': 2, 'q': '가족을 닮았다고 느끼는 습관이 있나요?'}, {'id': 20, 'cat': '가족', 'level': 2, 'q': '어린 시절 집에서 가장 행복했던 기억은?'}, {'id': 21, 'cat': '가족', 'level': 2, 'q': '가족과 닮았다는 말을 듣는 부분은?'}, {'id': 22, 'cat': '가족', 'level': 2, 'q': '가족에게 배워서 지금도 써먹는 것이 있나요?'}, {'id': 23, 'cat': '가족', 'level': 2, 'q': '앞으로 가족끼리 매년 함께하고 싶은 일이 있나요?'}, {'id': 24, 'cat': '가족', 'level': 2, 'q': '가족이 해준 말 중 아직 기억나는 말은?'}, {'id': 25, 'cat': '가족', 'level': 2, 'q': '어릴 때 가족에게 가장 많이 부탁했던 것은?'}, {'id': 26, 'cat': '가족', 'level': 2, 'q': '가족과 함께 도전해보고 싶은 취미는?'}, {'id': 27, 'cat': '가족', 'level': 2, 'q': '가족에게 고마웠던 사소한 순간은?'}, {'id': 28, 'cat': '가족', 'level': 2, 'q': '나이가 들고 나서 이해하게 된 가족의 모습이 있나요?'}, {'id': 29, 'cat': '가족', 'level': 2, 'q': '가족과 함께 가장 많이 웃었던 일은?'}, {'id': 30, 'cat': '가족', 'level': 2, 'q': '가족의 생일을 어떻게 축하하고 싶나요?'}, {'id': 31, 'cat': '가족', 'level': 2, 'q': '나와 가족의 취향이 가장 다른 부분은?'}, {'id': 32, 'cat': '가족', 'level': 2, 'q': '집에서만 보여주는 나의 모습은?'}, {'id': 33, 'cat': '가족', 'level': 2, 'q': '가족과 저녁을 보낸다면 뭘 하고 싶나요?'}, {'id': 34, 'cat': '가족', 'level': 2, 'q': '가족이 내게 자주 하는 조언은?'}, {'id': 35, 'cat': '가족', 'level': 2, 'q': '가족에게 만들어주고 싶은 요리는?'}, {'id': 36, 'cat': '가족', 'level': 2, 'q': '가족과 다시 가보고 싶은 장소는?'}, {'id': 37, 'cat': '가족', 'level': 3, 'q': '나에게 가족이라는 말은 어떤 의미인가요?'}, {'id': 38, 'cat': '가족', 'level': 3, 'q': '가족이라도 서로 존중해줬으면 하는 부분은?'}, {'id': 39, 'cat': '가족', 'level': 3, 'q': '가족끼리 편하게 지내려면 뭐가 가장 중요할까요?'}, {'id': 40, 'cat': '가족', 'level': 3, 'q': '가족 사이에도 혼자만의 시간이 필요한 이유는?'}, {'id': 41, 'cat': '가족', 'level': 3, 'q': '가족과 더 자주 나누고 싶은 이야기는?'}, {'id': 42, 'cat': '가족', 'level': 3, 'q': '집에서 가장 마음이 편해지는 순간은?'}, {'id': 43, 'cat': '가족', 'level': 3, 'q': '가족끼리 의견이 다를 때 어떻게 대화하나요?'}, {'id': 44, 'cat': '가족', 'level': 3, 'q': '나에게 가족 같은 존재가 있다면 어떤 사람인가요?'}, {'id': 45, 'cat': '가족', 'level': 3, 'q': '가족과의 추억 중 오래 간직하고 싶은 순간은?'}, {'id': 46, 'cat': '가족', 'level': 3, 'q': '가족에게 어떤 사람으로 기억되고 싶나요?'}, {'id': 47, 'cat': '가족', 'level': 4, 'q': '가족이 나를 아껴준다고 느끼는 순간은 언제인가요?'}, {'id': 48, 'cat': '가족', 'level': 4, 'q': '어른들의 어린 시절 이야기를 들어본 적이 있나요?'}, {'id': 49, 'cat': '가족', 'level': 4, 'q': '어릴 적 나에게 지금의 내가 해주고 싶은 말은?'}, {'id': 50, 'cat': '가족', 'level': 4, 'q': '혈연관계가 아니어도 가족처럼 느껴지는 사람이 있나요?'}, {'id': 51, 'cat': '가족', 'level': 4, 'q': '나이가 들면서 가족을 보는 눈이 어떻게 달라졌나요?'}, {'id': 52, 'cat': '가족', 'level': 4, 'q': '앞으로 가족과 어떤 추억을 만들고 싶나요?'}, {'id': 53, 'cat': '친구', 'level': 1, 'q': '친구와 만나면 가장 자주 먹는 음식은?'}, {'id': 54, 'cat': '친구', 'level': 1, 'q': '친구들과 여행을 간다면 바다와 산 중 어디가 좋나요?'}, {'id': 55, 'cat': '친구', 'level': 1, 'q': '친구와 노래방에 가면 부르는 노래는?'}, {'id': 56, 'cat': '친구', 'level': 1, 'q': '친구들과 모이면 주로 어떤 역할을 맡나요?'}, {'id': 57, 'cat': '친구', 'level': 1, 'q': '친구와 함께 하고 싶은 게임은?'}, {'id': 58, 'cat': '친구', 'level': 1, 'q': '친구에게 빌려주고 싶은 책은?'}, {'id': 59, 'cat': '친구', 'level': 1, 'q': '친구들과 하루 종일 놀 수 있다면 뭘 하고 싶나요?'}, {'id': 60, 'cat': '친구', 'level': 1, 'q': '친구와 함께 보기 좋은 영화 장르는?'}, {'id': 61, 'cat': '친구', 'level': 1, 'q': '친구들끼리 만든 유행어가 있나요?'}, {'id': 62, 'cat': '친구', 'level': 1, 'q': '친구가 갑자기 놀러 온다면 무엇을 준비할까요?'}, {'id': 63, 'cat': '친구', 'level': 1, 'q': '친구와 함께 가보고 싶은 축제는?'}, {'id': 64, 'cat': '친구', 'level': 1, 'q': '친구들과 보드게임을 한다면 무엇을 고르나요?'}, {'id': 65, 'cat': '친구', 'level': 1, 'q': '친구에게 가장 자주 보내는 이모티콘은?'}, {'id': 66, 'cat': '친구', 'level': 1, 'q': '친구와 같이 해보고 싶은 원데이 클래스는?'}, {'id': 67, 'cat': '친구', 'level': 1, 'q': '친구에게 소개하고 싶은 우리 동네 장소는?'}, {'id': 68, 'cat': '친구', 'level': 2, 'q': '친구와 처음 친해지게 된 계기는?'}, {'id': 69, 'cat': '친구', 'level': 2, 'q': '어떤 사람과 금방 친해지는 편인가요?'}, {'id': 70, 'cat': '친구', 'level': 2, 'q': '친구에게 받았던 기억에 남는 선물은?'}, {'id': 71, 'cat': '친구', 'level': 2, 'q': '친구와 함께 했던 가장 엉뚱한 경험은?'}, {'id': 72, 'cat': '친구', 'level': 2, 'q': '친구에게 알려주고 싶은 나만의 취미는?'}, {'id': 73, 'cat': '친구', 'level': 2, 'q': '학창 시절 친구들과 놀았던 기억 중 가장 재미있는 것은?'}, {'id': 74, 'cat': '친구', 'level': 2, 'q': '친구가 힘들 때 나는 어떤 방식으로 위로하나요?'}, {'id': 75, 'cat': '친구', 'level': 2, 'q': '친구와 밤새 이야기한 적이 있나요? 무슨 이야기였나요?'}, {'id': 76, 'cat': '친구', 'level': 2, 'q': '새로운 친구와 가까워지는 나만의 방법은?'}, {'id': 77, 'cat': '친구', 'level': 2, 'q': '친구의 사소한 행동에 고마웠던 적이 있나요?'}, {'id': 78, 'cat': '친구', 'level': 2, 'q': '친구와의 약속에서 중요하게 생각하는 것은?'}, {'id': 79, 'cat': '친구', 'level': 2, 'q': '친구들이 나를 웃게 만드는 순간은?'}, {'id': 80, 'cat': '친구', 'level': 2, 'q': '친구들과 다시 해보고 싶은 옛날 놀이는?'}, {'id': 81, 'cat': '친구', 'level': 2, 'q': '친구 덕분에 좋아하게 된 음식이나 취미가 있나요?'}, {'id': 82, 'cat': '친구', 'level': 2, 'q': '친구와 함께 처음 해본 일 중 기억나는 것은?'}, {'id': 83, 'cat': '친구', 'level': 3, 'q': '친구에게 서운한 일이 생기면 바로 이야기하는 편인가요?'}, {'id': 84, 'cat': '친구', 'level': 3, 'q': '멀리 사는 친구와는 어떻게 연락하고 지내나요?'}, {'id': 85, 'cat': '친구', 'level': 3, 'q': '어떤 친구와 있을 때 가장 편한가요?'}, {'id': 86, 'cat': '친구', 'level': 3, 'q': '친구 덕분에 달라진 나의 생각은?'}, {'id': 87, 'cat': '친구', 'level': 3, 'q': '친구를 믿을 만한 사람이라고 느꼈던 순간은?'}, {'id': 88, 'cat': '친구', 'level': 3, 'q': '내가 친구에게 가장 자주 주는 도움은?'}, {'id': 89, 'cat': '친구', 'level': 3, 'q': '아무 말 없이 있어도 편한 친구가 있나요?'}, {'id': 90, 'cat': '친구', 'level': 3, 'q': '예전과 비교해 친구를 사귀는 방식이 달라졌나요?'}, {'id': 91, 'cat': '친구', 'level': 4, 'q': '친구와 오래 알고 지내는 것과 자주 만나는 것 중 어느 쪽이 더 중요할까요?'}, {'id': 92, 'cat': '친구', 'level': 4, 'q': '친구와 멀어져도 붙잡지 않는 편인가요?'}, {'id': 93, 'cat': '친구', 'level': 4, 'q': '친구가 나를 오해하면 끝까지 풀려고 하는 편인가요?'}, {'id': 94, 'cat': '친구', 'level': 4, 'q': '친구가 잘못했을 때도 친구 편을 들어줘야 할까요?'}, {'id': 95, 'cat': '친구', 'level': 4, 'q': '친구와 지내면서 내가 고쳐야겠다고 느낀 점은?'}, {'id': 96, 'cat': '친구', 'level': 4, 'q': '오랜만에 만난 친구가 너무 달라져서 낯설었던 적이 있나요?'}, {'id': 97, 'cat': '친구', 'level': 4, 'q': '사는 환경이 많이 달라진 친구와도 예전처럼 지낼 수 있을까요?'}, {'id': 98, 'cat': '친구', 'level': 4, 'q': '친구가 단점을 이야기해 주면 어떤 기분이 드나요?'}, {'id': 99, 'cat': '친구', 'level': 4, 'q': '처음 만났는데도 오래된 친구처럼 편했던 사람이 있나요?'}, {'id': 100, 'cat': '친구', 'level': 4, 'q': '친구에게 어떤 사람이 되어주고 싶나요?'}, {'id': 101, 'cat': '일상', 'level': 1, 'q': '하루 중 가장 좋아하는 시간은?'}, {'id': 102, 'cat': '일상', 'level': 1, 'q': '최근에 가장 잘 산 물건은?'}, {'id': 103, 'cat': '일상', 'level': 1, 'q': '아무 일정 없는 하루에 무엇을 하고 싶나요?'}, {'id': 104, 'cat': '일상', 'level': 1, 'q': '요즘 가장 자주 듣는 노래는?'}, {'id': 105, 'cat': '일상', 'level': 1, 'q': '평생 한 가지 음식만 먹는다면 무엇인가요?'}, {'id': 106, 'cat': '일상', 'level': 1, 'q': '어릴 때 가장 좋아했던 간식은?'}, {'id': 107, 'cat': '일상', 'level': 1, 'q': '혼자 여행을 떠난다면 어디로 가고 싶나요?'}, {'id': 108, 'cat': '일상', 'level': 1, 'q': '요즘 기분을 좋게 만드는 사소한 것은?'}, {'id': 109, 'cat': '일상', 'level': 1, 'q': '최근 가장 크게 웃었던 순간은?'}, {'id': 110, 'cat': '일상', 'level': 1, 'q': '아침형 인간인가요, 저녁형 인간인가요?'}, {'id': 111, 'cat': '일상', 'level': 1, 'q': '가장 좋아하는 계절은?'}, {'id': 112, 'cat': '일상', 'level': 1, 'q': '다시 보고 싶은 영화나 드라마는?'}, {'id': 113, 'cat': '일상', 'level': 1, 'q': '한 달 동안 다른 직업을 해볼 수 있다면 뭘 해보고 싶나요?'}, {'id': 114, 'cat': '일상', 'level': 1, 'q': '학창 시절 좋아했던 과목은?'}, {'id': 115, 'cat': '일상', 'level': 1, 'q': '오늘 먹은 음식 중 가장 맛있었던 것은?'}, {'id': 116, 'cat': '일상', 'level': 1, 'q': '요즘 가장 즐겨 입는 옷은?'}, {'id': 117, 'cat': '일상', 'level': 1, 'q': '요즘 배우고 싶은 취미는?'}, {'id': 118, 'cat': '일상', 'level': 1, 'q': '가장 자신 있는 요리는?'}, {'id': 119, 'cat': '일상', 'level': 1, 'q': '가장 좋아하는 냄새는?'}, {'id': 120, 'cat': '일상', 'level': 1, 'q': '집에서 가장 좋아하는 공간은?'}, {'id': 121, 'cat': '일상', 'level': 1, 'q': '초능력을 하나 가질 수 있다면 무엇인가요?'}, {'id': 122, 'cat': '일상', 'level': 1, 'q': '요즘 자주 사용하는 이모티콘은?'}, {'id': 123, 'cat': '일상', 'level': 2, 'q': '나만의 스트레스 해소 방법은?'}, {'id': 124, 'cat': '일상', 'level': 2, 'q': '어릴 적 꿈은 무엇이었나요?'}, {'id': 125, 'cat': '일상', 'level': 2, 'q': '내가 생각하는 완벽한 주말은?'}, {'id': 126, 'cat': '일상', 'level': 2, 'q': '사람들이 잘 모르는 나의 취향은?'}, {'id': 127, 'cat': '일상', 'level': 2, 'q': '휴대폰 없이 하루를 보낸다면 뭘 하고 싶나요?'}, {'id': 128, 'cat': '일상', 'level': 2, 'q': '다시 가보고 싶은 여행지는?'}, {'id': 129, 'cat': '일상', 'level': 2, 'q': '요즘 가장 많이 하는 생각은?'}, {'id': 130, 'cat': '일상', 'level': 2, 'q': '갑자기 100만 원이 생기면 어떻게 쓸까요?'}, {'id': 131, 'cat': '일상', 'level': 2, 'q': '어릴 때 믿었던 엉뚱한 사실은?'}, {'id': 132, 'cat': '일상', 'level': 2, 'q': '나만의 독특한 습관은?'}, {'id': 133, 'cat': '일상', 'level': 2, 'q': '시간이 지나도 질리지 않는 취미는?'}, {'id': 134, 'cat': '일상', 'level': 2, 'q': '돈이 아깝지 않다고 생각하는 소비는?'}, {'id': 135, 'cat': '일상', 'level': 2, 'q': '최근에 알게 된 재미있는 사실은?'}, {'id': 136, 'cat': '일상', 'level': 2, 'q': '유튜브 채널을 만든다면 어떤 콘텐츠를 할까요?'}, {'id': 137, 'cat': '일상', 'level': 2, 'q': '아무리 피곤해도 꼭 하는 일은?'}, {'id': 138, 'cat': '일상', 'level': 2, 'q': '하루 중 가장 기다려지는 순간은?'}, {'id': 139, 'cat': '일상', 'level': 2, 'q': '나만의 소소한 사치는?'}, {'id': 140, 'cat': '일상', 'level': 2, 'q': '여행할 때 계획형인가요, 즉흥형인가요?'}, {'id': 141, 'cat': '일상', 'level': 2, 'q': '요즘 새롭게 좋아하게 된 것은?'}, {'id': 142, 'cat': '일상', 'level': 2, 'q': '일상을 조금 더 편하게 해준 물건은?'}, {'id': 143, 'cat': '일상', 'level': 2, 'q': '혼자 하는 것 중 가장 즐거운 활동은?'}, {'id': 144, 'cat': '일상', 'level': 2, 'q': '최근에 새롭게 도전해본 일은?'}, {'id': 145, 'cat': '일상', 'level': 2, 'q': '일주일에 한 번 꼭 하고 싶은 일은?'}, {'id': 146, 'cat': '일상', 'level': 3, 'q': '최근 내 일상에서 바꾸고 싶은 습관은?'}, {'id': 147, 'cat': '일상', 'level': 3, 'q': '어떤 날에 오늘 하루 잘 보냈다는 생각이 드나요?'}, {'id': 148, 'cat': '일상', 'level': 3, 'q': '바쁘더라도 꼭 지키고 싶은 나만의 시간은?'}, {'id': 149, 'cat': '일상', 'level': 3, 'q': '어떤 환경에서 가장 집중이 잘되나요?'}, {'id': 150, 'cat': '일상', 'level': 3, 'q': '바쁠 때는 어떻게 쉬는 편인가요?'}, {'id': 151, 'cat': '일상', 'level': 3, 'q': '꾸준히 뭔가를 해내는 나만의 방법이 있나요?'}, {'id': 152, 'cat': '일상', 'level': 3, 'q': '잘하는 일과 좋아하는 일이 같은 편인가요?'}, {'id': 153, 'cat': '일상', 'level': 3, 'q': '생활 속에서 바꿔봤더니 의외로 좋았던 습관이 있나요?'}, {'id': 154, 'cat': '일상', 'level': 4, 'q': '어떤 하루를 보내면 잘 살고 있다는 생각이 드나요?'}, {'id': 155, 'cat': '일상', 'level': 4, 'q': '누가 알아주지 않아도 계속하고 싶은 일이 있나요?'}, {'id': 156, 'cat': '일상', 'level': 4, 'q': '지금의 일상에서 가장 마음에 드는 부분은?'}, {'id': 157, 'cat': '일상', 'level': 4, 'q': '언젠가 꼭 해보고 싶은데 계속 미루고 있는 일이 있나요?'}, {'id': 158, 'cat': '일상', 'level': 4, 'q': '아무 계획 없는 하루를 좋아하는 편인가요?'}, {'id': 159, 'cat': '일상', 'level': 4, 'q': '걱정했던 일 중 막상 겪어보니 별일 아니었던 게 있나요?'}, {'id': 160, 'cat': '일상', 'level': 4, 'q': '시간을 아끼다가 오히려 즐거운 순간을 놓친 적이 있나요?'}, {'id': 161, 'cat': '일상', 'level': 4, 'q': '미래를 준비하느라 지금 놓치고 있는 즐거움이 있나요?'}, {'id': 162, 'cat': '일상', 'level': 4, 'q': '뜻대로 되지 않는 일이 생기면 어떻게 기분을 전환하나요?'}, {'id': 163, 'cat': '일상', 'level': 4, 'q': '돈과 시간에 제약이 없다면 가장 먼저 바꾸고 싶은 일상은?'}, {'id': 164, 'cat': '일상', 'level': 4, 'q': '마음이 가장 편안했던 때는 언제였나요?'}, {'id': 165, 'cat': '일상', 'level': 4, 'q': '나중에 지금의 일상에서 그리워질 것 같은 순간은?'}, {'id': 166, 'cat': '연말연초', 'level': 1, 'q': '올해 가장 맛있게 먹었던 음식은?'}, {'id': 167, 'cat': '연말연초', 'level': 1, 'q': '올해 가장 자주 들었던 노래는?'}, {'id': 168, 'cat': '연말연초', 'level': 1, 'q': '올해 가장 재미있게 본 영화나 영상은?'}, {'id': 169, 'cat': '연말연초', 'level': 1, 'q': '올해 가장 잘 샀다고 생각하는 물건은?'}, {'id': 170, 'cat': '연말연초', 'level': 1, 'q': '올해 기억에 남는 여행지는?'}, {'id': 171, 'cat': '연말연초', 'level': 1, 'q': '연말에 가장 먹고 싶은 음식은?'}, {'id': 172, 'cat': '연말연초', 'level': 1, 'q': '새해 첫날 하고 싶은 일은?'}, {'id': 173, 'cat': '연말연초', 'level': 1, 'q': '올해 가장 마음에 드는 사진은?'}, {'id': 174, 'cat': '연말연초', 'level': 1, 'q': '새해에 가보고 싶은 장소는?'}, {'id': 175, 'cat': '연말연초', 'level': 1, 'q': '올해 새롭게 발견한 맛집은?'}, {'id': 176, 'cat': '연말연초', 'level': 1, 'q': '새해에 도전하고 싶은 간단한 요리는?'}, {'id': 177, 'cat': '연말연초', 'level': 1, 'q': '올해 가장 기억나는 선물은?'}, {'id': 178, 'cat': '연말연초', 'level': 1, 'q': '올해를 영화 제목으로 표현한다면?'}, {'id': 179, 'cat': '연말연초', 'level': 1, 'q': '새해에 사고 싶은 소소한 물건은?'}, {'id': 180, 'cat': '연말연초', 'level': 1, 'q': '올해 새롭게 좋아하게 된 것이 있나요?'}, {'id': 181, 'cat': '연말연초', 'level': 1, 'q': '새해 첫 주말을 어떻게 보내고 싶나요?'}, {'id': 182, 'cat': '연말연초', 'level': 2, 'q': '올해 가장 크게 웃었던 일은?'}, {'id': 183, 'cat': '연말연초', 'level': 2, 'q': '올해 처음으로 해본 일은?'}, {'id': 184, 'cat': '연말연초', 'level': 2, 'q': '올해 꾸준히 지킨 작은 습관은?'}, {'id': 185, 'cat': '연말연초', 'level': 2, 'q': '올해 가장 기억에 남는 대화는?'}, {'id': 186, 'cat': '연말연초', 'level': 2, 'q': '올해 가장 즐거웠던 모임은?'}, {'id': 187, 'cat': '연말연초', 'level': 2, 'q': '새해에 조금 더 자주 만나고 싶은 사람은?'}, {'id': 188, 'cat': '연말연초', 'level': 2, 'q': '올해 예상보다 잘 풀린 일은?'}, {'id': 189, 'cat': '연말연초', 'level': 2, 'q': '내년에 꼭 배워보고 싶은 것은?'}, {'id': 190, 'cat': '연말연초', 'level': 2, 'q': '올해 시간 가는 줄 모르고 했던 일은?'}, {'id': 191, 'cat': '연말연초', 'level': 2, 'q': '올해 용기를 내서 해본 일이 있나요?'}, {'id': 192, 'cat': '연말연초', 'level': 2, 'q': '올해 가장 만족스러웠던 휴식은?'}, {'id': 193, 'cat': '연말연초', 'level': 2, 'q': '올해 새롭게 알게 된 나의 장점은?'}, {'id': 194, 'cat': '연말연초', 'level': 2, 'q': '올해 가장 많이 웃게 해준 사람은?'}, {'id': 195, 'cat': '연말연초', 'level': 2, 'q': '올해 다시 경험하고 싶은 하루는?'}, {'id': 196, 'cat': '연말연초', 'level': 2, 'q': '올해 기대 이상으로 좋았던 경험은?'}, {'id': 197, 'cat': '연말연초', 'level': 2, 'q': '올해 새롭게 생긴 관심사는?'}, {'id': 198, 'cat': '연말연초', 'level': 2, 'q': '올해 잊지 못할 칭찬은?'}, {'id': 199, 'cat': '연말연초', 'level': 2, 'q': '새해에 정리하고 싶은 물건이나 공간은?'}, {'id': 200, 'cat': '연말연초', 'level': 3, 'q': '올해의 나에게 가장 칭찬해주고 싶은 점은?'}, {'id': 201, 'cat': '연말연초', 'level': 3, 'q': '올해 생각이 달라진 일이 있나요?'}, {'id': 202, 'cat': '연말연초', 'level': 3, 'q': '올해 가장 많은 에너지를 쏟은 일은?'}, {'id': 203, 'cat': '연말연초', 'level': 3, 'q': '내년에는 덜 신경 쓰고 싶은 것은?'}, {'id': 204, 'cat': '연말연초', 'level': 3, 'q': '올해 스스로에게 약속하고 지킨 일은?'}, {'id': 205, 'cat': '연말연초', 'level': 3, 'q': '올해 작년보다 나아졌다고 느낀 점은?'}, {'id': 206, 'cat': '연말연초', 'level': 3, 'q': '내년에는 무엇에 시간을 더 쓰고 싶나요?'}, {'id': 207, 'cat': '연말연초', 'level': 3, 'q': '내년의 나를 위해 올해 마무리하고 싶은 일은?'}, {'id': 208, 'cat': '연말연초', 'level': 3, 'q': '올해 가장 의미 있었던 선택은?'}, {'id': 209, 'cat': '연말연초', 'level': 3, 'q': '올해 초와 지금, 중요하게 생각하는 일이 달라졌나요?'}, {'id': 210, 'cat': '연말연초', 'level': 3, 'q': '내년에는 어떤 일에 조금 더 용기를 내고 싶나요?'}, {'id': 211, 'cat': '연말연초', 'level': 3, 'q': '내년 이맘때 어떤 이야기를 하고 싶나요?'}, {'id': 212, 'cat': '연말연초', 'level': 4, 'q': '올해를 보내면서 앞으로 살고 싶은 모습이 달라졌나요?'}, {'id': 213, 'cat': '연말연초', 'level': 4, 'q': '올해 이루지 못한 목표 중 아직 아쉬운 것이 있나요?'}, {'id': 214, 'cat': '연말연초', 'level': 4, 'q': '내년에는 남의 눈치를 보지 않고 해보고 싶은 일이 있나요?'}, {'id': 215, 'cat': '연말연초', 'level': 4, 'q': '내년에 목표를 이루는 것만큼 챙기고 싶은 것은?'}, {'id': 216, 'cat': '연말연초', 'level': 4, 'q': '올해 실패했던 일 중 다시 도전해보고 싶은 게 있나요?'}, {'id': 217, 'cat': '연말연초', 'level': 4, 'q': '내년에는 어떤 사람이라는 말을 듣고 싶나요?'}, {'id': 218, 'cat': '연말연초', 'level': 4, 'q': '올해까지 믿어왔지만 이제는 생각이 달라진 게 있나요?'}, {'id': 219, 'cat': '연말연초', 'level': 4, 'q': '결과와 상관없이 올해 잘했다고 생각하는 선택은?'}, {'id': 220, 'cat': '연말연초', 'level': 4, 'q': '올해 가장 겁났지만 결국 해낸 일이 있나요?'}, {'id': 221, 'cat': '연말연초', 'level': 4, 'q': '내년에는 계획 없이 마음 가는 대로 해보고 싶은 일이 있나요?'}, {'id': 222, 'cat': '연말연초', 'level': 4, 'q': '올해 가장 나답게 지냈다고 느낀 순간은?'}, {'id': 223, 'cat': '연말연초', 'level': 4, 'q': '내년에 처음 해보고 싶은 도전은?'}, {'id': 224, 'cat': '연말연초', 'level': 4, 'q': '몇 년 뒤 올해를 돌아본다면 어떤 해로 기억할 것 같나요?'}, {'id': 225, 'cat': '연말연초', 'level': 4, 'q': '내년 이맘때의 나에게 딱 한마디만 한다면?'}, {'id': 226, 'cat': '창업', 'level': 1, 'q': '요즘 눈여겨보고 있는 브랜드나 서비스는?'}, {'id': 227, 'cat': '창업', 'level': 1, 'q': '하루 동안 어떤 가게든 운영해 볼 수 있다면 무엇을 열고 싶나요?'}, {'id': 228, 'cat': '창업', 'level': 1, 'q': '내가 좋아하는 일을 상품으로 만든다면 어떤 상품일까요?'}, {'id': 229, 'cat': '창업', 'level': 1, 'q': '최근 돈을 쓰고 만족했던 제품은 무엇인가요?'}, {'id': 230, 'cat': '창업', 'level': 1, 'q': '일상에서 불편해서 직접 해결해 보고 싶은 것은?'}, {'id': 231, 'cat': '창업', 'level': 1, 'q': '창업한다면 혼자 시작하고 싶은가요, 함께 시작하고 싶은가요?'}, {'id': 232, 'cat': '창업', 'level': 1, 'q': '내가 가장 잘할 수 있는 사업 분야는 무엇일까요?'}, {'id': 233, 'cat': '창업', 'level': 1, 'q': '동네에 새로 생겼으면 하는 가게나 서비스는?'}, {'id': 234, 'cat': '창업', 'level': 1, 'q': '100만 원으로 작은 사업을 시작한다면 무엇을 해볼까요?'}, {'id': 235, 'cat': '창업', 'level': 1, 'q': '가게를 연다면 인테리어를 어떤 분위기로 꾸미고 싶나요?'}, {'id': 236, 'cat': '창업', 'level': 1, 'q': '친구에게 추천하고 싶은 소규모 브랜드는?'}, {'id': 237, 'cat': '창업', 'level': 1, 'q': '내가 생각하는 재미있는 부업은 무엇인가요?'}, {'id': 238, 'cat': '창업', 'level': 1, 'q': '내 취미를 활용해서 수익을 낸다면 어떤 방법이 있을까요?'}, {'id': 239, 'cat': '창업', 'level': 1, 'q': '내가 좋아하는 광고나 홍보 문구는 무엇인가요?'}, {'id': 240, 'cat': '창업', 'level': 1, 'q': '내가 일하고 싶은 사무실은 어떤 모습인가요?'}, {'id': 241, 'cat': '창업', 'level': 1, 'q': '우리 동네에서 만든다면 잘 팔릴 것 같은 상품은?'}, {'id': 242, 'cat': '창업', 'level': 1, 'q': '사업을 홍보한다면 어떤 SNS를 써보고 싶나요?'}, {'id': 243, 'cat': '창업', 'level': 1, 'q': '창업팀에서 맡고 싶은 역할은 무엇인가요?'}, {'id': 244, 'cat': '창업', 'level': 2, 'q': '창업에 관심을 갖게 된 계기는 무엇인가요?'}, {'id': 245, 'cat': '창업', 'level': 2, 'q': '처음으로 직접 돈을 벌어본 경험은 어땠나요?'}, {'id': 246, 'cat': '창업', 'level': 2, 'q': '누군가 내 아이디어를 좋다고 말해준 경험이 있나요?'}, {'id': 247, 'cat': '창업', 'level': 2, 'q': '어떤 사람의 어떤 불편을 해결하고 싶나요?'}, {'id': 248, 'cat': '창업', 'level': 2, 'q': '사업을 시작하기 전에 가장 먼저 배우고 싶은 것은?'}, {'id': 249, 'cat': '창업', 'level': 2, 'q': '지금까지의 경험 중 사업에 활용할 수 있는 것은?'}, {'id': 250, 'cat': '창업', 'level': 2, 'q': '일하다가 불편해서 직접 바꿔보고 싶었던 일이 있나요?'}, {'id': 251, 'cat': '창업', 'level': 2, 'q': '제품이나 서비스를 처음 공개한다면 어디에서 해보고 싶나요?'}, {'id': 252, 'cat': '창업', 'level': 2, 'q': '생각만 하다가 실제로 해봤던 일이 있나요?'}, {'id': 253, 'cat': '창업', 'level': 2, 'q': '함께 일하고 싶은 동료에게 기대하는 태도는 무엇인가요?'}, {'id': 254, 'cat': '창업', 'level': 2, 'q': '내가 만들고 싶은 제품을 친구에게 어떻게 소개할까요?'}, {'id': 255, 'cat': '창업', 'level': 2, 'q': '가격을 정할 때 가장 신경 쓰는 부분은 무엇인가요?'}, {'id': 256, 'cat': '창업', 'level': 2, 'q': '내가 해본 일 중 가장 도전적이었던 경험은?'}, {'id': 257, 'cat': '창업', 'level': 2, 'q': '한 번 가본 가게에 다시 가게 되는 이유는 뭘까요?'}, {'id': 258, 'cat': '창업', 'level': 2, 'q': '사람들이 내 제품을 실제로 살지 어떻게 알아볼까요?'}, {'id': 259, 'cat': '창업', 'level': 2, 'q': '지역에서 창업한다면 어떤 장점을 활용하고 싶나요?'}, {'id': 260, 'cat': '창업', 'level': 2, 'q': '창업 선배에게 딱 한 가지 질문을 한다면 무엇인가요?'}, {'id': 261, 'cat': '창업', 'level': 3, 'q': '돈이 되는 일과 좋아하는 일 중 어느 쪽으로 사업을 해보고 싶나요?'}, {'id': 262, 'cat': '창업', 'level': 3, 'q': '고객이 원하는 것과 내가 만들고 싶은 것이 다르면 어떻게 할까요?'}, {'id': 263, 'cat': '창업', 'level': 3, 'q': '공동창업자와 의견이 다를 때 어떤 기준으로 결정하고 싶나요?'}, {'id': 264, 'cat': '창업', 'level': 3, 'q': '경쟁사가 내 아이디어를 따라 한다면 어떤 방식으로 대응할까요?'}, {'id': 265, 'cat': '창업', 'level': 3, 'q': '매출이 늘어도 유지하고 싶은 제품의 기준은 무엇인가요?'}, {'id': 266, 'cat': '창업', 'level': 3, 'q': '사업을 하면서 절대 타협하고 싶지 않은 가치는?'}, {'id': 267, 'cat': '창업', 'level': 3, 'q': '고객의 칭찬과 실제 구매 행동 중 무엇을 더 신뢰하나요?'}, {'id': 268, 'cat': '창업', 'level': 3, 'q': '사업 자금이 제한적이라면 어디에 가장 먼저 투자하고 싶나요?'}, {'id': 269, 'cat': '창업', 'level': 3, 'q': '제품을 더 다듬는 것과 일단 출시하는 것 중 어떤 쪽이 더 중요할까요?'}, {'id': 270, 'cat': '창업', 'level': 3, 'q': '수익성은 좋지만 흥미가 없는 사업을 계속할 수 있을까요?'}, {'id': 271, 'cat': '창업', 'level': 3, 'q': '창업 과정에서 주변 사람의 반대에 어떻게 대응하고 싶나요?'}, {'id': 272, 'cat': '창업', 'level': 3, 'q': '고객 불만이 반복된다면 무엇부터 돌아봐야 할까요?'}, {'id': 273, 'cat': '창업', 'level': 3, 'q': '어떤 상황이면 사업 방향을 바꿔야 할까요?'}, {'id': 274, 'cat': '창업', 'level': 4, 'q': '사업이 어려워져도 꼭 지키고 싶은 원칙은?'}, {'id': 275, 'cat': '창업', 'level': 4, 'q': '어느 정도면 사업에 성공했다고 말할 수 있을까요?'}, {'id': 276, 'cat': '창업', 'level': 4, 'q': '아무도 알아주지 않아도 계속 만들고 싶은 제품이 있나요?'}, {'id': 277, 'cat': '창업', 'level': 4, 'q': '사업을 하면 직장에 다닐 때보다 어떤 점이 자유로울 것 같나요?'}, {'id': 278, 'cat': '창업', 'level': 4, 'q': '언제까지 버티고 언제 사업을 접어야 한다고 생각하나요?'}, {'id': 279, 'cat': '창업', 'level': 4, 'q': '사업이 성공하더라도 절대 포기하고 싶지 않은 것은?'}, {'id': 280, 'cat': '창업', 'level': 4, 'q': '직원과 함께 일한다면 어떤 대표가 되고 싶나요?'}, {'id': 281, 'cat': '창업', 'level': 4, 'q': '사업이 잘되면 다른 창업자들에게 어떤 도움을 주고 싶나요?'}, {'id': 282, 'cat': '창업', 'level': 4, 'q': '크게 키우지 않고 오래 유지하는 작은 사업도 성공이라고 생각하나요?'}, {'id': 283, 'cat': '창업', 'level': 4, 'q': '내가 좋다고 믿는 제품을 고객이 원하지 않는다면 어떻게 할 건가요?'}, {'id': 284, 'cat': '창업', 'level': 4, 'q': '10년 후 내 사업을 돌아봤을 때 돈 말고도 남았으면 하는 것은?'}]
CATS=['전체','가족','친구','일상','연말연초','창업']
ALPH='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
class ApiError(Exception):
 def __init__(self,message,status=400):self.message=message;self.status=status

def normalize(r):
 if 'order' not in r:
  ids=[v['id'] for v in r['members'].values()]
  first=r.get('answerer')
  r['order']=([first]+[i for i in ids if i!=first] if first in ids else ids) if r.get('current') else []
  r['turn_index']=0
 r['answerer']=r['order'][r['turn_index']] if r['turn_index']<len(r['order']) else None
 return r

def pool_for(r):
 return [q for q in QUESTIONS if q['id'] not in r['seen'] and (r['cat']=='전체' or q['cat']==r['cat']) and (not r['level'] or q['level']==r['level'])]

def public(r,token):
 normalize(r);now=time.time(); cur=r['current']; mixing=bool(cur and now<r['reveal']); by_id={v['id']:v for v in r['members'].values()}
 host=token==r['host'];mine=bool(cur and r['answerer'] and r['members'][token]['id']==r['answerer']);last=mine and r['turn_index']==len(r['order'])-1
 remaining=len(pool_for(r))
 can_draw=not mixing and remaining>0 and (last or (host and (not cur or not r['answerer'])))
 can_advance=not mixing and mine and (not last or remaining==0)
 can_reroll=not mixing and mine and not last and r['turn_index']==0 and remaining>0
 return {'code':r['code'],'host':token==r['host'],'me':r['members'][token]['id'],'members':[{'id':v['id'],'name':v['name'],'host':k==r['host'],'online':now-v['last']<45} for k,v in r['members'].items()], 'cat':r['cat'],'level':r['level'],'round':r['round'],'turn_index':r['turn_index'],'order':[] if mixing else [{'id':i,'name':by_id[i]['name'],'online':now-by_id[i]['last']<45,'status':'done' if n<r['turn_index'] else 'current' if n==r['turn_index'] else 'waiting'} for n,i in enumerate(r['order']) if i in by_id],'completed':bool(cur and not r['answerer']),'can_draw':can_draw,'can_advance':can_advance,'can_reroll':can_reroll,'revision':r['revision'],'mixing':mixing,'remaining_ms':max(0,round((r['reveal']-now)*1000)) if mixing else 0,'question':None if mixing else cur,'answerer':None if mixing else r['answerer'],'answerer_name':None if mixing else next((v['name'] for v in r['members'].values() if v['id']==r['answerer']),None),'remaining':remaining}

def auth(data,ROOMS):
 r=ROOMS.get(str(data.get('code','')).upper()); token=data.get('token','')
 if not r or not isinstance(token,str) or token not in r['members']:raise ApiError('방이 없거나 입장 정보가 만료되었어요. 다시 입장해 주세요.',404)
 r['members'][token]['last']=time.time();r['updated']=time.time();return r,token

def add(r,name):
 if len(r['members'])>=50:raise ApiError('방의 정원은 50명이에요.')
 if any(v['name'].casefold()==name.casefold() for v in r['members'].values()):raise ApiError('이미 사용 중인 닉네임이에요.')
 token=secrets.token_urlsafe(32);r['members'][token]={'id':secrets.token_hex(8),'name':name,'last':time.time()};return token

def act(path,d,ROOMS):
 now=time.time()
 for k,r in list(ROOMS.items()):
  if now-r['updated']>86400:del ROOMS[k]
 if path in ('create','join'):
  name=str(d.get('name','')).strip()
  if not 1<=len(name)<=20:raise ApiError('닉네임은 1~20자로 입력해 주세요.')
  if path=='create':
   if len(ROOMS)>=500:raise ApiError('현재 방이 너무 많아요. 잠시 후 다시 시도해 주세요.',503)
   code=''.join(secrets.choice(ALPH) for _ in range(6))
   while code in ROOMS:code=''.join(secrets.choice(ALPH) for _ in range(6))
   r={'code':code,'members':{},'host':None,'cat':'전체','level':0,'round':0,'revision':0,'current':None,'answerer':None,'reveal':0,'seen':set(),'served':set(),'order':[],'turn_index':0,'updated':now};token=add(r,name);r['host']=token;ROOMS[code]=r
  else:
   r=ROOMS.get(str(d.get('code','')).strip().upper())
   if not r:raise ApiError('초대 코드를 다시 확인해 주세요.',404)
   token=add(r,name)
  return {'token':token,'state':public(r,token)}
 r,token=auth(d,ROOMS)
 if path=='state':return public(r,token)
 if path=='leave':
  if token==r['host']:
   del ROOMS[r['code']]
   return {'ok':True,'closed':True}
  mid=r['members'][token]['id'];del r['members'][token]
  if mid in r['order']:
   pos=r['order'].index(mid);r['order'].pop(pos)
   if pos<r['turn_index']:r['turn_index']-=1
  normalize(r)
  return {'ok':True}
 if r['reveal']>now:raise ApiError('카드를 섞고 있어요. 잠시 후 다시 시도해 주세요.',409)
 host=token==r['host'];mine=r['members'][token]['id']==r['answerer'];last=mine and r['turn_index']==len(r['order'])-1
 if path in ('settings','reset') and not host:raise ApiError('방장만 설정을 변경할 수 있어요.',403)
 if path in ('draw','advance','reroll','recover'):
  if d.get('revision')!=r['revision'] or d.get('turn_index')!=r['turn_index'] or d.get('answerer')!=r['answerer']:
   raise ApiError('이미 차례가 바뀌었어요. 다시 확인해 주세요.',409)
 if path=='settings':
  cat=d.get('cat');level=d.get('level')
  if cat not in CATS or type(level)!=int or level not in range(5):raise ApiError('잘못된 필터입니다.')
  r['cat']=cat;r['level']=level
 elif path=='draw':
  if not (last or (host and (not r['current'] or not r['answerer']))):raise ApiError('모든 참가자가 답변을 마쳐야 다음 질문을 뽑을 수 있어요.',403)
  pool=pool_for(r)
  if not pool:raise ApiError('남은 질문이 없어요. 방장에게 필터 변경을 요청해 주세요.')
  r['order']=[v['id'] for v in r['members'].values()];random.shuffle(r['order']);r['turn_index']=0;normalize(r)
  r['round']+=1;r['current']=random.choice(pool);r['seen'].add(r['current']['id']);r['revision']+=1;r['reveal']=now+2
 elif path=='advance':
  if not mine:raise ApiError('현재 답변자만 차례를 넘길 수 있어요.',403)
  if last and pool_for(r):raise ApiError('마지막 답변자는 다음 질문을 뽑아 주세요.',409)
  r['turn_index']+=1;normalize(r)
 elif path=='reroll':
  if not (mine and r['turn_index']==0 and not last):raise ApiError('첫 번째 답변자만 다시 뽑을 수 있어요.',403)
  pool=pool_for(r)
  if not pool:raise ApiError('남은 질문이 없어요.')
  r['current']=random.choice(pool);r['seen'].add(r['current']['id']);r['revision']+=1;r['reveal']=now+2
 elif path=='recover':
  current=next((v for v in r['members'].values() if v['id']==r['answerer']),None)
  if not host or not current or now-current['last']<45:raise ApiError('연결이 끊긴 답변자만 방장이 넘길 수 있어요.',403)
  r['order'].pop(r['turn_index']);normalize(r)
 elif path=='reset':r['seen'].clear()
 else:raise ApiError('지원하지 않는 요청입니다.',404)
 return public(r,token)


# All persistent state lives in Supabase. Version-based compare-and-swap prevents
# two independent Vercel invocations from overwriting each other's updates.
def rest(method, filters=None, payload=None):
    url=os.environ.get('SUPABASE_URL','').strip().rstrip('/')
    if url.endswith('/rest/v1'): url=url[:-8]
    key=os.environ.get('SUPABASE_SECRET_KEY','')
    if not url or not key: raise ApiError('서버 환경변수가 설정되지 않았어요.',503)
    endpoint=url+'/rest/v1/sai_rooms'
    if filters: endpoint+='?'+urlencode(filters)
    headers={'apikey':key,'Content-Type':'application/json','Prefer':'return=representation'}
    if not key.startswith('sb_secret_'): headers['Authorization']='Bearer '+key
    request=Request(endpoint, data=None if payload is None else json.dumps(payload,ensure_ascii=False).encode(), headers=headers, method=method)
    try:
        with urlopen(request,timeout=8) as resp: return resp.status,json.loads(resp.read() or b'[]')
    except HTTPError as e:
        if e.code==409: return 409,[]
        print('Supabase HTTP error',e.code,flush=True)
        raise ApiError('방 저장소 연결에 실패했어요. 서버 설정을 확인해 주세요.',503)
    except (URLError,TimeoutError): raise ApiError('방 저장소에 연결할 수 없어요.',503)

def encode_room(r):
    return {**r,'seen':sorted(r['seen']),'served':sorted(r['served'])}
def decode_room(r):
    return normalize({**r,'seen':set(r['seen']),'served':set(r.get('served',[]))})
def lookup(code):
    _,rows=rest('GET',{'code':'eq.'+code,'select':'code,version,state','limit':'1'})
    return rows[0] if rows else None

def execute(action,d):
    if action=='create':
        for _ in range(8):
            rooms={}; result=act(action,d,rooms); code=result['state']['code']
            status,_=rest('POST',payload={'code':code,'version':0,'state':encode_room(rooms[code]),'updated_at':utc()})
            if status!=409:return result
        raise ApiError('초대 코드 생성에 실패했어요. 다시 시도해 주세요.',503)
    code=str(d.get('code','')).strip().upper()
    if not re.fullmatch(r'[A-Z2-9]{6}',code):raise ApiError('초대 코드를 다시 확인해 주세요.',404)
    d={**d,'code':code}
    for attempt in range(8):
        row=lookup(code)
        if not row:raise ApiError('방장이 방을 종료했거나 방이 만료되었어요.',404)
        r=decode_room(row['state']); now=time.time()
        if now-r['updated']>86400:raise ApiError('방이 만료되었어요. 새 방을 만들어 주세요.',404)
        token=d.get('token')
        # Read-only polling; heartbeat persisted once per 10 seconds per member.
        if action=='state' and isinstance(token,str) and token in r['members'] and now-r['members'][token]['last']<10:
            return public(r,token)
        rooms={code:r}; result=act(action,d,rooms)
        filters={'code':'eq.'+code,'version':'eq.'+str(row['version'])}
        if code not in rooms: _,updated=rest('DELETE',filters)
        else: _,updated=rest('PATCH',filters,{'version':row['version']+1,'state':encode_room(rooms[code]),'updated_at':utc()})
        if updated:return result
        time.sleep(random.uniform(.015,.065)*(attempt+1))
    raise ApiError('다른 요청과 겹쳤어요. 다시 시도해 주세요.',409)

def utc():
    from datetime import datetime,timezone
    return datetime.now(timezone.utc).isoformat()

class handler(BaseHTTPRequestHandler):
    def send_data(self,obj,status=200):
        b=json.dumps(obj,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192:raise ApiError('잘못된 요청입니다.')
            d=json.loads(self.rfile.read(n))
            if not isinstance(d,dict):raise ApiError('잘못된 요청입니다.')
            action=d.pop('action',None)
            if action not in ('create','join','state','leave','settings','draw','reroll','reset','advance','recover'):raise ApiError('지원하지 않는 요청입니다.',404)
            self.send_data(execute(action,d))
        except ApiError as e:self.send_data({'error':e.message},e.status)
        except (ValueError,TypeError,KeyError):self.send_data({'error':'잘못된 요청입니다.'},400)
        except Exception as e:
            print('Room API error',type(e).__name__,flush=True);self.send_data({'error':'서버 오류가 발생했어요.'},500)
    def do_GET(self):
        link=parse_qs(urlsplit(self.path).query).get('url',[''])[0]
        if not 0<len(link)<=500 or urlsplit(link).scheme not in ('http','https'):return self.send_data({'error':'Invalid URL'},400)
        img=qrcode.make(link,image_factory=qrcode.image.svg.SvgPathImage);b=img.to_string();self.send_response(200);self.send_header('Content-Type','image/svg+xml');self.send_header('Cache-Control','public, max-age=300');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
