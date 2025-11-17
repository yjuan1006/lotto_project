from django.contrib import admin
import random
from .models import Draw, Ticket


@admin.register(Draw)
class DrawAdmin(admin.ModelAdmin):
    # 리스트 화면에 보일 컬럼들
    list_display = (
        "round",
        "draw_date",
        "n1", "n2", "n3", "n4", "n5", "n6",
        "bonus",
        "ticket_count",
        "created_at",
    )

    # 액션(드롭다운) 목록
    actions = ["generate_numbers"]

    def save_model(self, request, obj, form, change):
        """
        새 회차를 처음 저장할 때(numbers를 안 넣고 Round/날짜만 넣고 저장하는 경우),
        n1~n6, bonus를 랜덤으로 자동 채워준다.
        이미 있는 회차 수정(change=True)일 때는 사용자가 입력한 값 그대로 둠.
        """
        if not change:
            # 사용자가 직접 n1 을 입력 안 했으면(0 그대로라면) 랜덤으로 채운다
            if not all([obj.n1, obj.n2, obj.n3, obj.n4, obj.n5, obj.n6, obj.bonus]):
                nums = sorted(random.sample(range(1, 46), 6))
                bonus = random.choice([n for n in range(1, 46) if n not in nums])

                (
                    obj.n1,
                    obj.n2,
                    obj.n3,
                    obj.n4,
                    obj.n5,
                    obj.n6,
                ) = nums
                obj.bonus = bonus

                obj.winning_numbers = ",".join(map(str, nums))
                obj.bonus_number = bonus

        super().save_model(request, obj, form, change)

    def generate_numbers(self, request, queryset):
        """
        선택한 회차들의 번호를 다시 랜덤으로 생성하는 액션.
        (리스트 화면에서 액션 드롭다운으로 실행)
        """
        for draw in queryset:
            draw.generate_winning_numbers()
        self.message_user(request, "선택한 회차의 당첨 번호를 자동 생성했습니다.")

    generate_numbers.short_description = "선택한 회차의 당첨 번호 자동 생성"


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "draw", "numbers", "is_manual", "created_at")
    list_filter = ("draw", "is_manual")
