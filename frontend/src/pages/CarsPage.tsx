import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { Layout, Button, App, type TablePaginationConfig } from "antd";
import type { SorterResult } from "antd/es/table/interface";
import axios from "axios";
import api from "../api/client";
import { getFilterOptions } from "../api/client";
import { removeToken } from "../utils/auth";
import type { Car, CarFilters, PaginatedResponse, FilterOptions } from "../types";
import CarsFilters from "../components/CarsFilters";
import CarsTable from "../components/CarsTable";

const { Header, Content } = Layout;

export default function CarsPage() {
  const navigate = useNavigate();
  const { message } = App.useApp();

  const [cars, setCars] = useState<Car[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [filterOptions, setFilterOptions] = useState<FilterOptions | null>(null);

  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [sortBy, setSortBy] = useState("created_at");
  const [sortOrder, setSortOrder] = useState("desc");
  const [filters, setFilters] = useState<CarFilters>({});

  useEffect(() => {
    getFilterOptions()
      .then(setFilterOptions)
      .catch(() => message.error("Не удалось загрузить опции фильтров"));
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const fetchCars = useCallback(async () => {
    setLoading(true);
    try {
      const params = {
        page,
        page_size: pageSize,
        sort_by: sortBy,
        sort_order: sortOrder,
        ...filters,
      };
      const { data } = await api.get<PaginatedResponse<Car>>("/cars", { params });
      setCars(data.items);
      setTotal(data.total);
    } catch (err: unknown) {
      // 401 обрабатывается интерцептором (редирект на /login)
      if (axios.isAxiosError(err) && err.response?.status !== 401) {
        message.error("Ошибка загрузки данных");
      }
    } finally {
      setLoading(false);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page, pageSize, sortBy, sortOrder, filters]);

  useEffect(() => {
    fetchCars();
  }, [fetchCars]);

  const handleTableChange = (
    pagination: TablePaginationConfig,
    sorter: SorterResult<Car> | SorterResult<Car>[]
  ) => {
    if (pagination.current) setPage(pagination.current);
    if (pagination.pageSize) setPageSize(pagination.pageSize);

    // Сортировка (только single sort)
    const singleSorter = Array.isArray(sorter) ? sorter[0] : sorter;
    if (singleSorter?.field) {
      setSortBy(singleSorter.field as string);
      setSortOrder(singleSorter.order === "ascend" ? "asc" : "desc");
    }
  };

  const handleFilter = (newFilters: CarFilters) => {
    setFilters(newFilters);
    setPage(1);
  };

  const handleLogout = () => {
    removeToken();
    navigate("/login", { replace: true });
  };

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1 style={{ color: "#fff", margin: 0, fontSize: 18 }}>Автообъявления</h1>
        <Button onClick={handleLogout}>Выйти</Button>
      </Header>
      <Content style={{ padding: 24 }}>
        <CarsFilters onFilter={handleFilter} loading={loading} filterOptions={filterOptions} />
        <CarsTable
          cars={cars}
          total={total}
          page={page}
          pageSize={pageSize}
          loading={loading}
          sortBy={sortBy}
          sortOrder={sortOrder}
          onTableChange={handleTableChange}
        />
      </Content>
    </Layout>
  );
}
