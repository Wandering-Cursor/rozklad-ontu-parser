import httpx
import pytest
from pytest import MonkeyPatch, fixture

from ontu_parser.dataclasses.faculty import FacultyOption
from ontu_parser.dataclasses.group import GroupOption
from ontu_parser.dataclasses.schedule import MakeupSchedule
from ontu_parser.parser._async import AsyncParser


@fixture
def async_parser(monkeypatch: MonkeyPatch) -> AsyncParser:
    async def send_request(*args, **kwargs):
        method = kwargs.get("method")
        endpoint = kwargs.get("endpoint")
        if method == "GET" and endpoint == "view_reassignment_guest.php":
            with open("test/mocks/view_reassignment_guest__no_group.html", "rb") as f:  # noqa: ASYNC230
                return httpx.Response(
                    status_code=200,
                    content=f.read(),
                    request=httpx.Request("GET", "http://test"),
                )
        elif method == "POST" and endpoint == "view_reassignment_guest.php":
            with open("test/mocks/view_reassignment_guest__faculty.html", "rb") as f:  # noqa: ASYNC230
                return httpx.Response(
                    status_code=200,
                    content=f.read(),
                    request=httpx.Request("POST", "http://test"),
                )
        raise ValueError("Unhandled endpoint")

    parser = AsyncParser()
    monkeypatch.setattr(parser.sender, "send_request", send_request)

    return parser


@pytest.mark.asyncio
async def test_get_makeup_schedule_faculties(async_parser: AsyncParser):
    result = await async_parser.get_makeup_schedule_faculties()
    assert result == [
        FacultyOption(
            id_value="84730",
            title="Підготовче відділення ВШВО",
        ),
        FacultyOption(
            id_value="84731",
            title="Навчально-науковий інститут харчових технологій ім. М.О Грішина",
        ),
        FacultyOption(
            id_value="84732",
            title="Навчально-науковий інститут економіки, управління і бізнесу ім. Г.В. Вейнштейна",
        ),
        FacultyOption(
            id_value="84733",
            title="Навчально-науковий інститут зернового, переробного і хлібопекарського бізнесу ім. К.А. Богомаза",
        ),
        FacultyOption(
            id_value="84734",
            title="Навчально-науковий інститут готельно-ресторанного і туристичного бізнесу та енології ім. О.О. Преображенського.",
        ),
        FacultyOption(
            id_value="84735",
            title="Навчально-науковий інститут комп'ютерної інженерії, автоматизації, робототехніки та програмування ім. П.М. Платонова",
        ),
        FacultyOption(
            id_value="84736",
            title="Навчально-науковий інститут холоду, кріотехнологій та екоенергетики ім. В.С. Мартиновського",
        ),
    ]


@pytest.mark.asyncio
async def test_get_makeup_schedule_groups(async_parser: AsyncParser):
    groups = await async_parser.get_makeup_schedule_groups("TEST")
    assert groups is not None
    assert all(isinstance(group, GroupOption) for group in groups)
    assert groups[0] == GroupOption(
        faculty="TEST",
        name="БЗВП-10",
        subgroup="а",
    )


@pytest.mark.asyncio
async def test_get_makeup_schedule(async_parser: AsyncParser):
    schedule = await async_parser.get_makeup_schedule("TEST")
    assert schedule is not None
    assert isinstance(schedule, MakeupSchedule)
