import { useMemo } from "react";
import { Form, Select, InputNumber, Button, Row, Col } from "antd";
import type { CarFilters, FilterOptions } from "../types";

interface Props {
  onFilter: (filters: CarFilters) => void;
  loading: boolean;
  filterOptions: FilterOptions | null;
}

export default function CarsFilters({ onFilter, loading, filterOptions }: Props) {
  const [form] = Form.useForm<CarFilters>();
  const selectedBrand = Form.useWatch("brand", form);

  const modelOptions = useMemo(() => {
    if (!filterOptions) return [];
    if (!selectedBrand) return filterOptions.models;
    return filterOptions.models.filter((m) => m.brand === selectedBrand);
  }, [filterOptions, selectedBrand]);

  const yearOptions = useMemo(() => {
    if (!filterOptions) return [];
    const opts = [];
    for (let y = filterOptions.year_max; y >= filterOptions.year_min; y--) {
      opts.push({ value: y, label: String(y) });
    }
    return opts;
  }, [filterOptions]);

  const handleSubmit = (values: CarFilters) => {
    const cleaned: CarFilters = {};
    for (const [key, value] of Object.entries(values)) {
      if (value !== undefined && value !== null && value !== "") {
        cleaned[key as keyof CarFilters] = value;
      }
    }
    onFilter(cleaned);
  };

  const handleReset = () => {
    form.resetFields();
    onFilter({});
  };

  const handleBrandChange = () => {
    form.setFieldValue("model", undefined);
  };

  const filterSelectOption = (input: string, option?: { label: string }) =>
    (option?.label ?? "").toLowerCase().includes(input.toLowerCase());

  const priceFormatter = (value: number | undefined) =>
    value ? value.toLocaleString() : "";
  const priceParser = (value: string | undefined) =>
    value ? Number(value.replace(/\D/g, "")) : 0;

  return (
    <Form form={form} onFinish={handleSubmit} layout="vertical" style={{ marginBottom: 16 }}>
      <Row gutter={16}>
        <Col span={6}>
          <Form.Item name="brand" label="Марка">
            <Select
              showSearch
              allowClear
              placeholder="Toyota"
              options={filterOptions?.brands}
              filterOption={filterSelectOption}
              onChange={handleBrandChange}
              loading={!filterOptions}
            />
          </Form.Item>
        </Col>
        <Col span={6}>
          <Form.Item name="model" label="Модель">
            <Select
              showSearch
              allowClear
              placeholder="Prius"
              options={modelOptions}
              filterOption={filterSelectOption}
              loading={!filterOptions}
            />
          </Form.Item>
        </Col>
        <Col span={6}>
          <Form.Item name="color" label="Цвет">
            <Select
              showSearch
              allowClear
              placeholder="White"
              options={filterOptions?.colors}
              filterOption={filterSelectOption}
              loading={!filterOptions}
            />
          </Form.Item>
        </Col>
      </Row>
      <Row gutter={16}>
        <Col span={6}>
          <Form.Item name="year_from" label="Год от">
            <Select
              allowClear
              placeholder="2010"
              options={yearOptions}
              loading={!filterOptions}
            />
          </Form.Item>
        </Col>
        <Col span={6}>
          <Form.Item name="year_to" label="Год до">
            <Select
              allowClear
              placeholder="2025"
              options={yearOptions}
              loading={!filterOptions}
            />
          </Form.Item>
        </Col>
        <Col span={6}>
          <Form.Item name="price_from" label="Цена от (¥)">
            <InputNumber
              style={{ width: "100%" }}
              min={0}
              step={100000}
              formatter={priceFormatter}
              parser={priceParser}
            />
          </Form.Item>
        </Col>
        <Col span={6}>
          <Form.Item name="price_to" label="Цена до (¥)">
            <InputNumber
              style={{ width: "100%" }}
              min={0}
              step={100000}
              formatter={priceFormatter}
              parser={priceParser}
            />
          </Form.Item>
        </Col>
      </Row>
      <Row gutter={16}>
        <Col>
          <Button type="primary" htmlType="submit" loading={loading}>
            Найти
          </Button>
        </Col>
        <Col>
          <Button onClick={handleReset}>Сбросить</Button>
        </Col>
      </Row>
    </Form>
  );
}
