from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .models import Draw, Ticket
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
import random

def home(request):
    latest_draw = Draw.objects.order_by("-round").first()
    return render(request, "lotto/home.html", {"latest_draw": latest_draw})

@login_required
def buy_ticket(request):
    latest_draw = Draw.objects.order_by("-round").first()
    if not latest_draw:
        return HttpResponse("아직 등록된 회차가 없습니다. 관리자에게 문의하세요.")

    if request.method == "POST":
        mode = request.POST.get("mode")  # "manual" or "auto"

        if mode == "manual":
            nums = [
                int(request.POST.get(f"n{i}"))
                for i in range(1, 7)
            ]
        else:  # auto
            nums = sorted(random.sample(range(1, 46), 6))

        numbers_str = ",".join(str(n) for n in nums)

        Ticket.objects.create(
            user=request.user,
            draw=latest_draw,
            numbers=numbers_str,
            is_manual=(mode == "manual"),
        )
        return redirect("lotto:my_tickets")

    return render(request, "lotto/buy_ticket.html", {"latest_draw": latest_draw})

@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user).select_related("draw").order_by("-created_at")
    return render(request, "lotto/my_tickets.html", {"tickets": tickets})

def calculate_result(ticket: Ticket, draw: Draw):
    """티켓과 당첨 번호를 비교해서 (일치 개수, 보너스 여부, 등수, 상금)을 계산"""
    nums = set(int(x) for x in ticket.numbers.split(","))
    winning = {draw.n1, draw.n2, draw.n3, draw.n4, draw.n5, draw.n6}
    bonus = draw.bonus

    match_count = len(nums & winning)
    bonus_match = bonus in nums

    rank = None
    prize = 0

    # 간단한 로또 규칙 (원래 6/45 기준)
    if match_count == 6:
        rank, prize = 1, 2_000_000_000
    elif match_count == 5 and bonus_match:
        rank, prize = 2, 50_000_000
    elif match_count == 5:
        rank, prize = 3, 1_500_000
    elif match_count == 4:
        rank, prize = 4, 50_000
    elif match_count == 3:
        rank, prize = 5, 5_000

    return match_count, bonus_match, rank, prize

@login_required
def check_results(request):
    # 가장 최근 회차 기준으로 결과 확인 (필요하면 특정 회차 선택 기능도 나중에 추가 가능)
    latest_draw = Draw.objects.order_by("-round").first()
    if not latest_draw:
        return HttpResponse("아직 등록된 회차가 없습니다. 관리자에게 문의하세요.")

    tickets = Ticket.objects.filter(user=request.user, draw=latest_draw).order_by("-created_at")

    result_list = []
    for t in tickets:
        match_count, bonus_match, rank, prize = calculate_result(t, latest_draw)
        result_list.append({
            "ticket": t,
            "match_count": match_count,
            "bonus_match": bonus_match,
            "rank": rank,
            "prize": prize,
        })

    context = {
        "draw": latest_draw,
        "results": result_list,
    }
    return render(request, "lotto/results.html", context)

def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("lotto:home")  
    else:
        form = UserCreationForm()

    return render(request, "lotto/signup.html", {"form": form})