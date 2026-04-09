from __future__ import annotations

from datetime import datetime


DATE_FMT = "%Y-%m-%d"


def parse_date(value: str):
    return datetime.strptime(value.strip(), DATE_FMT).date()


def parse_number(value: str) -> float:
    cleaned = value.replace(",", "").replace("원", "").strip()
    return float(cleaned)


def ask_text(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("값이 비어 있어요. 다시 입력해 주세요.")


def ask_date(prompt: str):
    while True:
        raw = ask_text(prompt)
        try:
            return parse_date(raw)
        except ValueError:
            print("날짜 형식이 올바르지 않아요. 예: 2023-01-15")


def ask_number(prompt: str, min_value: float | None = None) -> float:
    while True:
        raw = ask_text(prompt)
        try:
            value = parse_number(raw)
            if min_value is not None and value < min_value:
                print(f"{min_value} 이상으로 입력해 주세요.")
                continue
            return value
        except ValueError:
            print("숫자로 입력해 주세요. 예: 3500000 또는 3,500,000")


def ask_mode() -> str:
    print("\n어떤 방식으로 계산할까요?")
    print("1) 간편 모드: 월급 1개만으로 평균임금 추정")
    print("2) 상세 모드: 최근 3개월 임금 총액과 일수 입력")

    while True:
        mode = ask_text("선택(1 또는 2): ")
        if mode in {"1", "2"}:
            return mode
        print("1 또는 2로 입력해 주세요.")


def calc_service_days(start_date, end_date) -> int:
    if end_date < start_date:
        raise ValueError("퇴사일은 입사일보다 빠를 수 없습니다.")
    return (end_date - start_date).days + 1


def calc_average_daily_wage_simple(monthly_wage: float) -> float:
    # 간편 추정: 월급 x 12 / 365
    return monthly_wage * 12 / 365


def calc_average_daily_wage_detail(total_wage_3m: float, days_3m: float) -> float:
    return total_wage_3m / days_3m


def calc_severance_pay(avg_daily_wage: float, service_days: int) -> float:
    # 퇴직금 = 1일 평균임금 x 30일 x (재직일수 / 365)
    return avg_daily_wage * 30 * (service_days / 365)


def run_once() -> None:
    print("=" * 54)
    print("퇴직금 대화형 계산기")
    print("날짜 형식: YYYY-MM-DD")
    print("* 참고: 실제 지급액은 회사 규정/법령/평균임금 산정 방식에 따라 달라질 수 있어요.")
    print("=" * 54)

    start_date = ask_date("입사일을 입력해 주세요 (예: 2020-03-01): ")
    end_date = ask_date("퇴사일을 입력해 주세요 (예: 2026-04-09): ")

    try:
        service_days = calc_service_days(start_date, end_date)
    except ValueError as exc:
        print(f"\n입력 오류: {exc}")
        return

    mode = ask_mode()

    if mode == "1":
        monthly_wage = ask_number("세전 월급(기본 추정값)을 입력해 주세요: ", min_value=0)
        avg_daily_wage = calc_average_daily_wage_simple(monthly_wage)
        mode_label = "간편 모드"
        basis_text = f"월급 {monthly_wage:,.0f}원 기준 추정"
    else:
        total_wage_3m = ask_number("최근 3개월 임금 총액을 입력해 주세요: ", min_value=0)
        days_3m = ask_number("해당 3개월의 총 일수를 입력해 주세요 (보통 89~92): ", min_value=1)
        avg_daily_wage = calc_average_daily_wage_detail(total_wage_3m, days_3m)
        mode_label = "상세 모드"
        basis_text = f"3개월 임금 총액 {total_wage_3m:,.0f}원 / {days_3m:.0f}일"

    severance = calc_severance_pay(avg_daily_wage, service_days)

    print("\n" + "-" * 54)
    print("계산 결과")
    print("-" * 54)
    print(f"입사일: {start_date}")
    print(f"퇴사일: {end_date}")
    print(f"재직일수(포함 계산): {service_days:,}일")
    print(f"계산 모드: {mode_label}")
    print(f"평균임금 산정 기준: {basis_text}")
    print(f"1일 평균임금: {avg_daily_wage:,.0f}원")
    print(f"예상 퇴직금: {severance:,.0f}원")
    print("-" * 54)


def main() -> None:
    while True:
        run_once()
        again = ask_text("\n다시 계산할까요? (y/n): ").lower()
        if again not in {"y", "yes"}:
            print("종료합니다.")
            break


if __name__ == "__main__":
    main()

