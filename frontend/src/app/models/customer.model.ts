export interface Customer {
  id: number;
  name: string;
  email: string;
  status: CustomerStatus;
  department: CustomerDepartment;
}

export type CustomerStatus = 'Active' | 'Inactive' | 'Pending';
export type CustomerDepartment = 'IT' | 'HR' | 'Finance' | 'Operations';

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
  messages?: string[];
}

export interface OptionsResponse {
  statuses: CustomerStatus[];
  departments: CustomerDepartment[];
}
