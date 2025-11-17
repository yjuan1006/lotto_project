from django.db import models
from django.contrib.auth.models import User
import random


class Draw(models.Model):
    """로또 추첨 회차 정보"""
    round = models.PositiveIntegerField(unique=True)   # 회차 번호
    draw_date = models.DateField()                     # 추첨 날짜

    # 당첨 번호 6개 + 보너스 (기존에 쓰던 필드)
    n1 = models.PositiveSmallIntegerField(blank=True, null=True)
    n2 = models.PositiveSmallIntegerField(blank=True, null=True)
    n3 = models.PositiveSmallIntegerField(blank=True, null=True)
    n4 = models.PositiveSmallIntegerField(blank=True, null=True)
    n5 = models.PositiveSmallIntegerField(blank=True, null=True)
    n6 = models.PositiveSmallIntegerField(blank=True, null=True)
    bonus = models.PositiveSmallIntegerField(blank=True, null=True)


    # (선택) 문자열로도 저장해두고 싶을 때 사용
    winning_numbers = models.CharField(max_length=50, blank=True)
    bonus_number = models.PositiveSmallIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def generate_winning_numbers(self):
        """
        회차의 당첨 번호를 랜덤으로 다시 생성.
        - n1~n6, bonus 필드 업데이트
        - winning_numbers / bonus_number도 같이 업데이트
        """
        nums = sorted(random.sample(range(1, 46), 6))
        bonus = random.choice([n for n in range(1, 46) if n not in nums])

        (
            self.n1,
            self.n2,
            self.n3,
            self.n4,
            self.n5,
            self.n6,
        ) = nums
        self.bonus = bonus

        self.winning_numbers = ",".join(map(str, nums))
        self.bonus_number = bonus

        self.save()

    def ticket_count(self):
        """이 회차에 판매된 티켓 개수"""
        return self.ticket_set.count()

    def __str__(self):
        return f"{self.round}회차"


class Ticket(models.Model):
    """사용자가 구매한 로또 티켓"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    draw = models.ForeignKey(Draw, on_delete=models.CASCADE)
    numbers = models.CharField(max_length=20)          # 예: "1,5,10,23,33,40"
    is_manual = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.draw.round}회차 [{self.numbers}]"
