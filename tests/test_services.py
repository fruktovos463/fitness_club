import os
import pytest

from app.database import Database
from app.services import FitnessService


@pytest.fixture()
def service(tmp_path):
    db_path = os.path.join(tmp_path, "fitness.db")
    return FitnessService(Database(db_path))


@pytest.fixture()
def sample(service):
    """Готовый набор: клиент + активный абонемент."""
    cid = service.create_client("Иванов Иван", "+79991234567")
    mid = service.create_membership(
        cid, "Месячный", "2026-11-01", "2026-12-31", 12, 5000
    )
    return {"client_id": cid, "membership_id": mid}


def test_create_and_list_clients(service):
    service.create_client("Петров Пётр", "+79990001122")
    clients = service.list_clients()
    assert len(clients) == 1
    assert clients[0]["full_name"] == "Петров Пётр"


def test_create_membership(service, sample):
    memberships = service.list_memberships()
    assert len(memberships) == 1
    assert memberships[0]["visits_left"] == 12
    assert memberships[0]["price"] == 5000


def test_register_visit_decreases_balance(service, sample):
    mid = sample["membership_id"]
    service.register_visit(mid, "2026-11-15", "Первое занятие")
    m = service.list_memberships()[0]
    assert m["visits_left"] == 11
    assert len(service.list_visits()) == 1


def test_register_visit_out_of_range(service, sample):
    # Посещение вне срока действия абонемента (абонемент до 31 декабря)
    with pytest.raises(ValueError):
        service.register_visit(sample["membership_id"], "2027-05-01")


def test_register_visit_when_empty(service, sample):
    mid = sample["membership_id"]
    # Тратим все 12 посещений
    for _ in range(12):
        service.register_visit(mid, "2026-11-15")

    # 13-е посещение должно выдать ошибку
    with pytest.raises(ValueError):
        service.register_visit(mid, "2026-11-16")


def test_search_clients(service):
    service.create_client("Сидоров Сидор", "+79995554433")
    service.create_client("Иванов Иван", "+79991234567")

    res = service.search_clients("сидоров")
    assert len(res) == 1
    assert res[0]["full_name"] == "Сидоров Сидор"


def test_sort_memberships_by_price(service):
    cid1 = service.create_client("Клиент 1", "+71111111111")
    cid2 = service.create_client("Клиент 2", "+72222222222")
    service.create_membership(cid1, "Дешевый", "2026-11-01", "2026-12-01", 8, 3000)
    service.create_membership(cid2, "Дорогой", "2026-11-01", "2026-12-01", 12, 7000)

    memberships = service.list_memberships()
    sorted_m = service.sort_memberships(memberships, by="price", reverse=False)

    assert sorted_m[0]["price"] == 3000
    assert sorted_m[1]["price"] == 7000


def test_statistics(service, sample):
    mid = sample["membership_id"]
    service.register_visit(mid, "2026-11-15")

    stats = service.statistics()
    assert stats["clients"] == 1
    assert stats["memberships"] == 1
    assert stats["visits"] == 1
    assert stats["income"] == 5000