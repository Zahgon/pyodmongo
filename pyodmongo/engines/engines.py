from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient, UpdateMany, DeleteOne, DeleteMany
from pymongo.results import BulkWriteResult
from datetime import datetime, timezone
from bson import ObjectId
from bson.codec_options import CodecOptions
from ..models.db_model import DbModel
from ..models.id_model import Id
from ..models.responses import DbResponse
from ..models.query_operators import QueryOperator
from ..models.sort_operators import SortOperator
from ..models.paginate import ResponsePaginate
from ..models.db_field_info import DbField
from typing import TypeVar, Type, Union
from concurrent.futures import ThreadPoolExecutor
from .utils import consolidate_dict, mount_base_pipeline
from ..services.verify_subclasses import is_subclass
from asyncio import gather
from math import ceil


Model = TypeVar("Model", bound=DbModel)


class _Engine:
    """
    Base class for database operations, providing common functionality for both synchronous and asynchronous engines.

    Attributes:
        _client (MongoClient): The MongoDB client.
        _db (Database): The database instance.
        _tz_info (timezone): The timezone information.
    """

    def __init__(self, Client, mongo_uri, db_name, tz_info: timezone = None):
        """
        Initialize the database engine.

        Args:
            Client (type): The MongoDB client class.
            mongo_uri (str): The MongoDB URI.
            db_name (str): The database name.
            tz_info (timezone, optional): The timezone information. Defaults to None.
        """
        self._client = Client(mongo_uri)
        self._db = self._client[db_name]
        self._tz_info = tz_info

    def _query(self, query: QueryOperator, raw_query: dict) -> dict:
        """
        Construct a query dictionary from a QueryOperator or a raw query.

        Args:
            query (QueryOperator): The query operator.
            raw_query (dict): The raw query dictionary.

        Returns:
            dict: The constructed query dictionary.
        """
        pass

    def _sort(self, sort: QueryOperator, raw_sort: dict) -> dict:
        """
        Construct a sort dictionary from a SortOperator or a raw sort.

        Args:
            sort (QueryOperator): The sort operator.
            raw_sort (dict): The raw sort dictionary.

        Returns:
            dict: The constructed sort dictionary.
        """
        pass

    def _set_tz_info(self, tz_info: timezone):
        """
        Set the timezone information.

        Args:
            tz_info (timezone): The timezone information.

        Returns:
            timezone: The set timezone information.
        """
        pass

    def _update_many_operation(
        self, obj: Type[Model], query_dict: dict, now, upsert: bool, populate: bool
    ):
        """
        Create an UpdateMany operation for bulk updates.

        Args:
            obj (DbModel): The database model object.
            query_dict (dict): The query dictionary.
            now (datetime): The current datetime.

        Returns:
            UpdateMany: The UpdateMany operation.
        """
        pass

    def _create_delete_operations_list(
        self, query: QueryOperator, raw_query: dict, delete_one: bool
    ):
        """
        Create a list of delete operations.

        Args:
            query (QueryOperator): The query operator.
            raw_query (dict): The raw query dictionary.
            delete_one (bool): Flag to indicate whether to delete one or many documents.

        Returns:
            list: The list of delete operations.
        """
        pass

    def _create_save_operations_list(
        self,
        objs: list[Type[Model]],
        query: QueryOperator,
        raw_query: dict,
        upsert: bool,
        populate: bool,
    ):
        """
        Create lists of indexes and save operations for bulk writes.

        Args:
            objs (list[DbModel]): The list of database model objects.
            query (QueryOperator): The query operator.
            raw_query (dict): The raw query dictionary.

        Returns:
            tuple: A tuple containing indexes, operations, and the current datetime.
        """
        pass

    def _after_save(
        self, result: BulkWriteResult, objs: list[Model], collection_name: str, now
    ):
        """
        Perform post-save operations.

        Args:
            result (BulkWriteResult): The bulk write result.
            objs (list[DbModel]): The list of database model objects.
            collection_name (str): The name of the collection.
            now (datetime): The current datetime.
        """
        pass

    def _db_response(self, result: BulkWriteResult):
        """
        Create a database response object from a bulk write result.

        Args:
            result (BulkWriteResult): The bulk write result.

        Returns:
            DbResponse: The database response object.
        """
        pass

    def _aggregate_cursor(
        self,
        Model: Type[Model],
        pipeline,
        tz_info: timezone,
    ):
        """
        Create an aggregation cursor with the specified pipeline and timezone information.

        Args:
            Model (DbModel): The database model class.
            pipeline (list): The aggregation pipeline.
            tz_info (timezone): The timezone information.

        Returns:
            CommandCursor: The aggregation cursor.
        """
        pass

    def _aggregate_pipeline(
        self,
        Model: Type[Model],
        query: QueryOperator,
        raw_query: dict,
        sort: SortOperator,
        raw_sort: dict,
        populate: bool,
        pipeline: list | None,
        populate_db_fields: list[DbField] | None,
        paginate: int,
        current_page: int,
        docs_per_page: int,
        no_paginate_limit: int | None,
    ) -> dict:
        """
        Construct an aggregation pipeline.

        Args:
            Model (DbModel): The database model class.
            query (QueryOperator): The query operator.
            raw_query (dict): The raw query dictionary.
            sort (SortOperator): The sort operator.
            raw_sort (dict): The raw sort dictionary.
            populate (bool): Flag to indicate whether to populate related documents.

        Returns:
            tuple: A tuple containing the pipeline, query, and sort dictionaries.
        """
        pass


class AsyncDbEngine(_Engine):
    """
    Asynchronous database engine class that extends the base engine to provide asynchronous operations.
    """

    def __init__(self, mongo_uri, db_name, tz_info: timezone = None):
        """
        Initialize the asynchronous database engine.

        Args:
            mongo_uri (str): The MongoDB URI.
            db_name (str): The database name.
            tz_info (timezone, optional): The timezone information. Defaults to None.
        """
        super().__init__(
            Client=AsyncIOMotorClient,
            mongo_uri=mongo_uri,
            db_name=db_name,
            tz_info=tz_info,
        )

    async def save_all(
        self,
        obj_list: list[Model],
        populate: bool = False,
    ) -> dict[str, DbResponse]:
        """
        Save a list of objects to the database.

        Args:
            obj_list (list[DbModel]): The list of database model objects.
        """
        pass

    async def save(
        self,
        obj: Model,
        query: QueryOperator = None,
        raw_query: dict = None,
        upsert: bool = True,
        populate: bool = False,
    ) -> DbResponse:
        """
        Save a single object to the database.

        Args:
            obj (DbModel): The database model object.
            query (QueryOperator, optional): The query operator. Defaults to None.
            raw_query (dict, optional): The raw query dictionary. Defaults to None.

        Returns:
            DbResponse: The database response object.
        """
        pass

    async def find_one(
        self,
        Model: Type[Model],
        query: QueryOperator = None,
        raw_query: dict = None,
        sort: SortOperator = None,
        raw_sort: dict = None,
        populate: bool = False,
        pipeline: list = None,
        populate_db_fields: list[DbField] | None = None,
        as_dict: bool = False,
        tz_info: timezone = None,
    ) -> Model:
        """
        Asynchronously finds a single document in the database that matches the query criteria.

        This method constructs and executes an aggregation pipeline to find one document.
        It supports complex queries, sorting, and populating referenced fields.

        Args:
            Model: The DbModel class to perform the query on.
            query: A QueryOperator for filtering documents. Defaults to None.
            raw_query: A raw dictionary for MongoDB query. Defaults to None.
            sort: A SortOperator for sorting the result. Defaults to None.
            raw_sort: A raw dictionary for MongoDB sorting. Defaults to None.
            populate: If True, populates referenced documents. Defaults to False.
            pipeline: A custom aggregation pipeline to use. Defaults to None.
            populate_db_fields: A list of specific DbFields to populate. Defaults to None.
            as_dict: If True, returns the document as a dictionary. Defaults to False.
            tz_info: Timezone information for decoding datetime objects. Defaults to None.

        Returns:
            The matched document as a model instance or a dictionary, or None if no
            document is found.
        """
        pass

    async def find_many(
        self,
        Model: Type[Model],
        query: QueryOperator = None,
        raw_query: dict = None,
        sort: SortOperator = None,
        raw_sort: dict = None,
        populate: bool = False,
        pipeline: list = None,
        populate_db_fields: list[DbField] | None = None,
        as_dict: bool = False,
        tz_info: timezone = None,
        paginate: bool = False,
        current_page: int = 1,
        docs_per_page: int = 1000,
        no_paginate_limit: int | None = None,
    ) -> Union[list[Model], ResponsePaginate]:
        """
        Asynchronously finds multiple documents in the database that match the query criteria.

        This method supports filtering, sorting, populating referenced fields, and pagination.
        If pagination is enabled, it returns a paginated response object.

        Args:
            Model: The DbModel class to perform the query on.
            query: A QueryOperator for filtering documents. Defaults to None.
            raw_query: A raw dictionary for MongoDB query. Defaults to None.
            sort: A SortOperator for sorting the results. Defaults to None.
            raw_sort: A raw dictionary for MongoDB sorting. Defaults to None.
            populate: If True, populates referenced documents. Defaults to False.
            pipeline: A custom aggregation pipeline to use. Defaults to None.
            populate_db_fields: A list of specific DbFields to populate. Defaults to None.
            as_dict: If True, returns documents as dictionaries. Defaults to False.
            tz_info: Timezone information for decoding datetime objects. Defaults to None.
            paginate: If True, enables pagination. Defaults to False.
            current_page: The page number to retrieve. Defaults to 1.
            docs_per_page: The number of documents per page. Defaults to 1000.
            no_paginate_limit: The maximum number of documents to return when pagination is disabled. Defaults to None.

        Returns:
            A list of documents or a ResponsePaginate object with the paginated results.
        """
        pass

    async def delete(
        self,
        Model: Type[Model],
        query: QueryOperator = None,
        raw_query: dict = None,
        delete_one: bool = False,
    ) -> DbResponse:
        """
        Delete documents from the database.

        Args:
            Model (DbModel): The database model class.
            query (QueryOperator, optional): The query operator. Defaults to None.
            raw_query (dict, optional): The raw query dictionary. Defaults to None.
            delete_one (bool, optional): Flag to delete a single document. Defaults to False.

        Returns:
            DbResponse: The database response object.
        """
        pass


class DbEngine(_Engine):
    """
    Synchronous database engine class that extends the base engine to provide synchronous operations.
    """

    def __init__(self, mongo_uri, db_name, tz_info: timezone = None):
        """
        Initialize the synchronous database engine.

        Args:
            mongo_uri (str): The MongoDB URI.
            db_name (str): The database name.
            tz_info (timezone, optional): The timezone information. Defaults to None.
        """
        super().__init__(
            Client=MongoClient,
            mongo_uri=mongo_uri,
            db_name=db_name,
            tz_info=tz_info,
        )

    def save_all(
        self,
        obj_list: list[Model],
        populate: bool = False,
    ) -> dict[str, DbResponse]:
        """
        Save a list of objects to the database.

        Args:
            obj_list (list[DbModel]): The list of database model objects.
        """
        pass

    def save(
        self,
        obj: Model,
        query: QueryOperator = None,
        raw_query: dict = None,
        upsert: bool = True,
        populate: bool = False,
    ) -> DbResponse:
        """
        Save a single object to the database.

        Args:
            obj (DbModel): The database model object.
            query (QueryOperator, optional): The query operator. Defaults to None.
            raw_query (dict, optional): The raw query dictionary. Defaults to None.

        Returns:
            DbResponse: The database response object.
        """
        pass

    def find_one(
        self,
        Model: Type[Model],
        query: QueryOperator = None,
        raw_query: dict = None,
        sort: SortOperator = None,
        raw_sort: dict = None,
        populate: bool = False,
        pipeline: list = None,
        populate_db_fields: list[DbField] | None = None,
        as_dict: bool = False,
        tz_info: timezone = None,
    ) -> Model:
        """
        Synchronously finds a single document in the database that matches the query criteria.

        This method constructs and executes an aggregation pipeline to find one document.
        It supports complex queries, sorting, and populating referenced fields.

        Args:
            Model: The DbModel class to perform the query on.
            query: A QueryOperator for filtering documents. Defaults to None.
            raw_query: A raw dictionary for MongoDB query. Defaults to None.
            sort: A SortOperator for sorting the result. Defaults to None.
            raw_sort: A raw dictionary for MongoDB sorting. Defaults to None.
            populate: If True, populates referenced documents. Defaults to False.
            pipeline: A custom aggregation pipeline to use. Defaults to None.
            populate_db_fields: A list of specific DbFields to populate. Defaults to None.
            as_dict: If True, returns the document as a dictionary. Defaults to False.
            tz_info: Timezone information for decoding datetime objects. Defaults to None.

        Returns:
            The matched document as a model instance or a dictionary, or None if no
            document is found.
        """
        pass

    def find_many(
        self,
        Model: Type[Model],
        query: QueryOperator = None,
        raw_query: dict = None,
        sort: SortOperator = None,
        raw_sort: dict = None,
        populate: bool = False,
        pipeline: list = None,
        populate_db_fields: list[DbField] | None = None,
        as_dict: bool = False,
        tz_info: timezone = None,
        paginate: bool = False,
        current_page: int = 1,
        docs_per_page: int = 1000,
        no_paginate_limit: int | None = None,
    ) -> Union[list[Model], ResponsePaginate]:
        """
        Synchronously finds multiple documents in the database that match the query criteria.

        This method supports filtering, sorting, populating referenced fields, and pagination.
        If pagination is enabled, it returns a paginated response object.

        Args:
            Model: The DbModel class to perform the query on.
            query: A QueryOperator for filtering documents. Defaults to None.
            raw_query: A raw dictionary for MongoDB query. Defaults to None.
            sort: A SortOperator for sorting the results. Defaults to None.
            raw_sort: A raw dictionary for MongoDB sorting. Defaults to None.
            populate: If True, populates referenced documents. Defaults to False.
            pipeline: A custom aggregation pipeline to use. Defaults to None.
            populate_db_fields: A list of specific DbFields to populate. Defaults to None.
            as_dict: If True, returns documents as dictionaries. Defaults to False.
            tz_info: Timezone information for decoding datetime objects. Defaults to None.
            paginate: If True, enables pagination. Defaults to False.
            current_page: The page number to retrieve. Defaults to 1.
            docs_per_page: The number of documents per page. Defaults to 1000.
            no_paginate_limit: The maximum number of documents to return when pagination is disabled. Defaults to None.

        Returns:
            A list of documents or a ResponsePaginate object with the paginated results.
        """
        pass

    def delete(
        self,
        Model: Type[Model],
        query: QueryOperator = None,
        raw_query: dict = None,
        delete_one: bool = False,
    ) -> DbResponse:
        """
        Delete documents from the database.

        Args:
            Model (DbModel): The database model class.
            query (QueryOperator, optional): The query operator. Defaults to None.
            raw_query (dict, optional): The raw query dictionary. Defaults to None.
            delete_one (bool, optional): Flag to delete a single document. Defaults to False.

        Returns:
            DbResponse: The database response object.
        """
        pass
