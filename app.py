import streamlit as st
from omok_utils import *

st.set_page_config(page_title='오목', layout='wide')   # 15칸이 들어가게 넓은 화면

MARK = {BLACK: '⚫', WHITE: '⚪', EMPTY: '　'}     # 판 글자 → 버튼에 보일 모양

def new_game(first):                              # 새 판 : 먼저 둘 돌을 받아 시작
    st.session_state.board = make_board()
    st.session_state.stone = first
    st.session_state.result = ''                  # '' 진행 중 / '흑' / '백' / '무승부'
    st.session_state.msg = ''                     # 3-3 경고 문구
    st.session_state.history = []                 # [미션] 둔 순서 [(r, c), ...]
    st.session_state.page = 'play'

def go_start():                                   # [새 게임] : 순서 선택 화면으로
    st.session_state.page = 'start'

def go_home():                                    # [처음으로 돌아가기] : 전적도 0부터
    st.session_state.wins = {BLACK: 0, WHITE: 0}
    st.session_state.page = 'start'

def undo():                                       # [미션] 무르기 : 마지막 수 되돌리기
    r, c = st.session_state.history.pop()
    st.session_state.stone = st.session_state.board[r][c]   # 그 돌을 둔 사람 차례로
    st.session_state.board[r][c] = EMPTY
    st.session_state.msg = ''

if 'page' not in st.session_state:                # 처음 접속했을 때만
    go_home()

st.title('⚫ 오목 ⚪')
st.caption('기말 프로젝트 예시 — 기본 미션 : 마지막 수 표시 · 무르기')

# ① 시작 화면 : 흑 · 백 중 먼저 둘 돌 고르기
if st.session_state.page == 'start':
    first = st.radio('먼저 둘 돌을 고르세요', [BLACK, WHITE], horizontal=True)
    if st.button('게임 시작', type='primary'):
        new_game(first)
        st.rerun()

# ② 게임 화면 : 버튼 판 · 판정
else:
    board = st.session_state.board
    history = st.session_state.history
    done = st.session_state.result != ''
    if not done:
        st.write(f'**{MARK[st.session_state.stone]} {st.session_state.stone} 차례**입니다.')
    if history:                                   # [미션] 마지막 수 안내
        lr, lc = history[-1]
        st.caption(f'마지막 수 : {board[lr][lc]} ({lr}, {lc}) · 총 {len(history)}수')
    if st.session_state.msg:
        st.warning(st.session_state.msg)

    last = history[-1] if history else None      # [미션] 마지막으로 둔 칸
    for r in range(SIZE):
        cols = st.columns(SIZE, gap='small')
        for c in range(SIZE):
            if (r, c) == last:                    # [미션] 마지막 수는 빨간 버튼
                kind = 'primary'
            else:
                kind = 'secondary'
            clicked = cols[c].button(MARK[board[r][c]], key=f'{r}-{c}', type=kind,
                                     use_container_width=True)
            if clicked and not done and board[r][c] == EMPTY:
                stone = st.session_state.stone
                board[r][c] = stone
                history.append((r, c))            # [미션] 둔 순서 기록
                st.session_state.msg = ''
                if is_win(board, r, c):
                    st.session_state.result = stone
                    st.session_state.wins[stone] += 1
                elif is_double_three(board, r, c):
                    board[r][c] = EMPTY                    # 3-3이면 되돌리기
                    history.pop()                          # [미션] 기록도 지우기
                    st.session_state.msg = '3-3 금지 자리입니다. 다른 곳에 두세요.'
                elif is_full(board):
                    st.session_state.result = '무승부'
                else:
                    st.session_state.stone = next_turn(stone)
                st.rerun()

    # ③ 결과
    if st.session_state.result == '무승부':
        st.info('무승부입니다.')
    elif done:
        st.success(f'{st.session_state.result}이 이겼습니다!')

    c1, c2, c3 = st.columns(3)
    c1.button('무르기', on_click=undo, disabled=done or not history,   # [미션]
              use_container_width=True)
    c2.button('새 게임', on_click=go_start, use_container_width=True)
    c3.button('처음으로 돌아가기', on_click=go_home, use_container_width=True)

# ④ 전적 · 게임 규칙 (항상 아래에)
wins = st.session_state.wins
st.subheader(f'전적 : 흑 {wins[BLACK]}승, 백 {wins[WHITE]}승')
st.markdown('''
**게임 규칙**
- 15×15 판에 흑과 백이 번갈아 한 개씩 돌을 놓는다.
- 가로 · 세로 · 대각선으로 5개를 먼저 이으면 승리한다.
- 흑 · 백 모두 **3-3 금지** : 한 번에 열린 3을 두 줄 만드는 자리에는 둘 수 없다.
- 마지막에 둔 돌은 빨간 칸으로 표시된다.
- [무르기] : 마지막 한 수를 되돌리고, 그 돌을 둔 사람이 다시 둔다. (게임이 끝나면 쓸 수 없다)
- [새 게임] : 전적은 그대로, 먼저 둘 돌을 다시 고른다.
- [처음으로 돌아가기] : 전적을 0승부터 다시 시작한다.
''')
