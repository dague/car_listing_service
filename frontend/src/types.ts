export interface Car {
  id: number;
  brand: string;
  model: string;
  year: number;
  price: number;
  color: string;
  brand_en: string | null;
  model_en: string | null;
  color_en: string | null;
  url: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface FilterOption {
  value: string;
  label: string;
}

export interface ModelFilterOption {
  value: string;
  label: string;
  brand: string;
}

export interface FilterOptions {
  brands: FilterOption[];
  models: ModelFilterOption[];
  colors: FilterOption[];
  year_min: number;
  year_max: number;
}

export interface CarFilters {
  brand?: string;
  model?: string;
  color?: string;
  year_from?: number;
  year_to?: number;
  price_from?: number;
  price_to?: number;
}
