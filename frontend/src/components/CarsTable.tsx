import { Table, type TablePaginationConfig } from "antd";
import type { SorterResult } from "antd/es/table/interface";
import type { ColumnsType } from "antd/es/table";
import { LinkOutlined } from "@ant-design/icons";
import type { Car } from "../types";

interface Props {
  cars: Car[];
  total: number;
  page: number;
  pageSize: number;
  loading: boolean;
  sortBy: string;
  sortOrder: string;
  onTableChange: (
    pagination: TablePaginationConfig,
    sorter: SorterResult<Car> | SorterResult<Car>[]
  ) => void;
}

function formatPrice(price: number): string {
  return `¥${price.toLocaleString("ja-JP")}`;
}

export default function CarsTable({
  cars,
  total,
  page,
  pageSize,
  loading,
  sortBy,
  sortOrder,
  onTableChange,
}: Props) {
  const antSortOrder = sortOrder === "asc" ? ("ascend" as const) : ("descend" as const);

  const columns: ColumnsType<Car> = [
    {
      title: "Марка",
      dataIndex: "brand",
      key: "brand",
      sorter: true,
      sortOrder: sortBy === "brand" ? antSortOrder : null,
      render: (_, car) => car.brand_en || car.brand,
    },
    {
      title: "Модель",
      dataIndex: "model",
      key: "model",
      sorter: true,
      sortOrder: sortBy === "model" ? antSortOrder : null,
      render: (_, car) => car.model_en || car.model,
    },
    {
      title: "Цвет",
      dataIndex: "color",
      key: "color",
      render: (_, car) => car.color_en || car.color,
      width: 120,
    },
    {
      title: "Год",
      dataIndex: "year",
      key: "year",
      sorter: true,
      sortOrder: sortBy === "year" ? antSortOrder : null,
      width: 100,
    },
    {
      title: "Цена",
      dataIndex: "price",
      key: "price",
      sorter: true,
      sortOrder: sortBy === "price" ? antSortOrder : null,
      render: (price: number) => formatPrice(price),
      width: 150,
    },
    {
      title: "",
      dataIndex: "url",
      key: "url",
      render: (url: string) => (
        <a href={url} target="_blank" rel="noopener noreferrer">
          <LinkOutlined />
        </a>
      ),
      width: 50,
    },
  ];

  return (
    <Table<Car>
      columns={columns}
      dataSource={cars}
      rowKey="id"
      loading={loading}
      pagination={{
        current: page,
        pageSize: pageSize,
        total: total,
        showSizeChanger: true,
        pageSizeOptions: ["10", "20", "50", "100"],
        showTotal: (total) => `Всего: ${total}`,
      }}
      onChange={(pagination, _filters, sorter) => {
        onTableChange(pagination, sorter);
      }}
    />
  );
}
