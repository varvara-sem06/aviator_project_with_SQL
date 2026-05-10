from abc import ABC, abstractmethod


class APIClient(ABC):

    @abstractmethod
    def get_data(self, *args, **kwargs):
        """Получение данных из API"""
        pass

    @abstractmethod
    def _parse_response(self, response):
        """Преобразовать ответ API в нужный формат"""
        pass
