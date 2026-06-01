import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from model_bakery import baker

from students.models import Course


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def course_factory():
    def factory(*args, **kwargs):
        return baker.make(Course, *args, **kwargs)
    return factory


# Проверка получения одного курса
@pytest.mark.django_db
def test_get_course(client, course_factory):
    course = course_factory()
    url = reverse('course-detail', args=[course.id])
    response = client.get(url)
    assert response.status_code == 200
    assert response.data['id'] == course.id
    assert response.data['name'] == course.name


# Проверка получения списка курсов
@pytest.mark.django_db
def test_get_courses_list(client, course_factory):
    courses = course_factory(_quantity=3)
    url = reverse('course-list')
    response = client.get(url)
    assert response.status_code == 200
    assert len(response.data) == 3


# Фильтрация по ID
@pytest.mark.django_db
def test_filter_courses_by_id(client, course_factory):
    courses = course_factory(_quantity=5)
    target_course = courses[2]
    url = reverse('course-list')
    response = client.get(url, data={'id': target_course.id})
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['id'] == target_course.id


# Фильтрация по name
@pytest.mark.django_db
def test_filter_courses_by_name(client, course_factory):
    course_factory(name="Python")
    course_factory(name="Django")
    url = reverse('course-list')
    response = client.get(url, data={'name': 'Python'})
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['name'] == 'Python'


# Создание курса
@pytest.mark.django_db
def test_create_course(client):
    data = {'name': 'Новый курс'}
    url = reverse('course-list')
    response = client.post(url, data, format='json')
    assert response.status_code == 201
    assert response.data['name'] == 'Новый курс'


# Обновление курса
@pytest.mark.django_db
def test_update_course(client, course_factory):
    course = course_factory()
    data = {'name': 'Обновлённый курс'}
    url = reverse('course-detail', args=[course.id])
    response = client.patch(url, data, format='json')
    assert response.status_code == 200
    assert response.data['name'] == 'Обновлённый курс'


# Удаление курса
@pytest.mark.django_db
def test_delete_course(client, course_factory):
    course = course_factory()
    url = reverse('course-detail', args=[course.id])
    response = client.delete(url)
    assert response.status_code == 204
    response = client.get(url)
    assert response.status_code == 404