import re
import itertools
from itertools import combinations

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st


# 1. 타이어 규격 분석기
# 기존 코드의 parse_tire_size 로직을 거의 그대로 유지했습니다.
def parse_tire_size(size_str):
    match = re.search(r'(\d+)[^\d]+(\d+)[^\d]+(\d+)', size_str)
    if not match:
        return None, None
    width = int(match.group(1))
    aspect_ratio = int(match.group(2))
    wheel_inch = int(match.group(3))
    od = round((width * (aspect_ratio / 100) * 2) + (wheel_inch * 25.4))
    return od, width


# 2. 3D 원기둥(실린더) 렌더링 함수
# 기존 코드의 draw_cylinder 로직을 거의 그대로 유지했습니다.
def draw_cylinder(ax, cx, cy, cz, radius, height, axis='z', color='gray'):
    """중심점(cx,cy,cz)을 기준으로 특정 방향(axis)을 향하는 원기둥을 그립니다."""
    theta = np.linspace(0, 2 * np.pi, 12)

    if axis == 'z':  # 평치
        z = np.linspace(cz - height / 2, cz + height / 2, 2)
        theta_grid, z_grid = np.meshgrid(theta, z)
        x_grid = radius * np.cos(theta_grid) + cx
        y_grid = radius * np.sin(theta_grid) + cy
        ax.plot_surface(x_grid, y_grid, z_grid, color=color, alpha=0.8, shade=True)

    elif axis == 'x':  # 폭 자투리 세움
        x = np.linspace(cx - height / 2, cx + height / 2, 2)
        theta_grid, x_grid = np.meshgrid(theta, x)
        y_grid = radius * np.cos(theta_grid) + cy
        z_grid = radius * np.sin(theta_grid) + cz
        ax.plot_surface(x_grid, y_grid, z_grid, color=color, alpha=0.8, shade=True)

    elif axis == 'y':  # 길이 자투리 세움
        y = np.linspace(cy - height / 2, cy + height / 2, 2)
        theta_grid, y_grid = np.meshgrid(theta, y)
        x_grid = radius * np.cos(theta_grid) + cx
        z_grid = radius * np.sin(theta_grid) + cz
        ax.plot_surface(x_grid, y_grid, z_grid, color=color, alpha=0.8, shade=True)


# 3. 계산 로직 분리
# 기존 simulate_container 안의 계산부를 Streamlit 표/카드로 보여주기 위해 별도 함수화했습니다.
def calculate_container(tire_od, tire_h, cont_w=2352, cont_l=12032, cont_h=2698):
    CONT_W, CONT_L, CONT_H = cont_w, cont_l, cont_h

    flat_w_count = CONT_W // tire_od
    flat_h_count = CONT_H // tire_h
    w_remain = CONT_W - (flat_w_count * tire_od)
    stand_w_count = w_remain // tire_h
    stand_h_count = CONT_H // tire_od
    main_l_count = CONT_L // tire_od

    l_remain = CONT_L - (main_l_count * tire_od)
    extra_l_count = l_remain // tire_h
    extra_w_count = CONT_W // tire_od
    extra_h_count = CONT_H // tire_od

    total_main_flat = flat_w_count * flat_h_count * main_l_count
    total_width_extra = stand_w_count * stand_h_count * main_l_count
    total_main = (flat_w_count * flat_h_count + stand_w_count * stand_h_count) * main_l_count
    total_extra = extra_l_count * extra_w_count * extra_h_count
    total_tires = total_main + total_extra

    return {
        "CONT_W": CONT_W,
        "CONT_L": CONT_L,
        "CONT_H": CONT_H,
        "flat_w_count": flat_w_count,
        "flat_h_count": flat_h_count,
        "w_remain": w_remain,
        "stand_w_count": stand_w_count,
        "stand_h_count": stand_h_count,
        "main_l_count": main_l_count,
        "l_remain": l_remain,
        "extra_l_count": extra_l_count,
        "extra_w_count": extra_w_count,
        "extra_h_count": extra_h_count,
        "total_main_flat": total_main_flat,
        "total_width_extra": total_width_extra,
        "total_extra": total_extra,
        "total_tires": total_tires,
    }


# 4. 3D 시각화 로직
# 기존 simulate_container 안의 시각화부를 Streamlit에서 fig로 출력하도록 반환합니다.
def make_3d_figure(tire_od, tire_h, result):
    CONT_W, CONT_L, CONT_H = result["CONT_W"], result["CONT_L"], result["CONT_H"]

    fig = plt.figure(figsize=(12, 9))
    ax = fig.add_subplot(111, projection='3d')

    # 컨테이너 뼈대
    for s, e in combinations(np.array(list(itertools.product([0, CONT_W], [0, CONT_L], [0, CONT_H]))), 2):
        if np.sum(np.abs(s - e)) in [CONT_W, CONT_L, CONT_H]:
            ax.plot3D(*zip(s, e), color="blue", alpha=0.2)

    r = tire_od / 2
    h = tire_h

    flat_w_count = result["flat_w_count"]
    flat_h_count = result["flat_h_count"]
    stand_w_count = result["stand_w_count"]
    stand_h_count = result["stand_h_count"]
    main_l_count = result["main_l_count"]
    extra_l_count = result["extra_l_count"]
    extra_w_count = result["extra_w_count"]
    extra_h_count = result["extra_h_count"]
    total_tires = result["total_tires"]

    # 그룹 1: 메인 평치
    for i in range(flat_w_count):
        for j in range(main_l_count):
            for k in range(flat_h_count):
                draw_cylinder(ax, i * tire_od + r, j * tire_od + r, k * h + h / 2, r, h, axis='z', color='#404040')

    # 그룹 2: 폭 자투리 세움
    offset_x = flat_w_count * tire_od
    for i in range(stand_w_count):
        for j in range(main_l_count):
            for k in range(stand_h_count):
                draw_cylinder(ax, offset_x + i * h + h / 2, j * tire_od + r, k * tire_od + r, r, h, axis='x', color='crimson')

    # 그룹 3: 길이 자투리 세움
    offset_y = main_l_count * tire_od
    for i in range(extra_w_count):
        for j in range(extra_l_count):
            for k in range(extra_h_count):
                draw_cylinder(ax, i * tire_od + r, offset_y + j * h + h / 2, k * tire_od + r, r, h, axis='y', color='royalblue')

    ax.set_title(f'Tire Loading 3D (OD:{tire_od}, H:{tire_h}) - Total: {total_tires}', fontweight='bold')
    ax.set_xlabel('Width (X)')
    ax.set_ylabel('Length (Y)')
    ax.set_zlabel('Height (Z)')
    ax.set_box_aspect([CONT_W, CONT_L, CONT_H])

    return fig


# 5. Streamlit 화면 구성
st.set_page_config(
    page_title="타이어 평치 적재 3D 시뮬레이터",
    page_icon="🛞",
    layout="wide",
)

st.title("🛞 타이어 평치 적재 최대 개수 및 3D 시뮬레이터")
st.caption("기존 Python 계산 로직을 유지하면서 Streamlit 웹 화면에서 입력·결과·3D 시각화를 확인할 수 있도록 변환한 버전입니다.")

with st.sidebar:
    st.header("입력값")
    size_input = st.text_input("타이어 규격", value="205/55R16", help="예: 205/55R16")

    st.subheader("컨테이너 내부 치수(mm)")
    cont_w = st.number_input("폭 Width", min_value=1, value=2352, step=1)
    cont_l = st.number_input("길이 Length", min_value=1, value=12032, step=1)
    cont_h = st.number_input("높이 Height", min_value=1, value=2698, step=1)

    run_button = st.button("시뮬레이션 실행", type="primary", use_container_width=True)

calc_od, calc_h = parse_tire_size(size_input.strip())

if calc_od is None:
    st.warning("⚠️ 타이어 규격을 인식할 수 없습니다. 예: 205/55R16 형식으로 입력해 주세요.")
else:
    st.info(f"[타이어 규격] 외경(OD): **{calc_od}mm**, 폭(H): **{calc_h}mm**")

    if run_button or size_input:
        result = calculate_container(calc_od, calc_h, cont_w, cont_l, cont_h)

        st.subheader("📊 적재 시뮬레이션 결과")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("메인 평치 적재", f"{result['total_main_flat']:,}개")
        col2.metric("남는 폭 자투리 세움", f"{result['total_width_extra']:,}개")
        col3.metric("남는 길이 자투리 세움", f"{result['total_extra']:,}개")
        col4.metric("총 적재 가능 개수", f"{result['total_tires']:,}개")

        with st.expander("상세 계산값 보기", expanded=False):
            st.write({
                "폭 방향 평치 개수": int(result["flat_w_count"]),
                "높이 방향 평치 단수": int(result["flat_h_count"]),
                "길이 방향 메인 열 수": int(result["main_l_count"]),
                "남는 폭(mm)": int(result["w_remain"]),
                "폭 자투리 세움 개수": int(result["stand_w_count"]),
                "폭 자투리 세움 높이 단수": int(result["stand_h_count"]),
                "남는 길이(mm)": int(result["l_remain"]),
                "길이 자투리 세움 개수": int(result["extra_l_count"]),
                "길이 자투리 폭 방향 개수": int(result["extra_w_count"]),
                "길이 자투리 높이 단수": int(result["extra_h_count"]),
            })

        st.subheader("🧱 3D 시뮬레이션")
        with st.spinner("3D 시뮬레이터 실행중..."):
            fig = make_3d_figure(calc_od, calc_h, result)
            st.pyplot(fig, clear_figure=True)

st.markdown("---")
st.caption("※ 본 모델은 단순 기하학 기반 적재 수량 산정 모델입니다. 실제 적재 가능성은 작업 방식, 변형, 마찰, 안전 기준에 따라 달라질 수 있습니다.")
