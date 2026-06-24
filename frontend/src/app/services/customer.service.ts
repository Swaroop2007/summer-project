import { Injectable } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Observable, throwError } from 'rxjs';
import { catchError, map } from 'rxjs/operators';
import { ApiResponse, Customer, OptionsResponse } from '../models/customer.model';

@Injectable({ providedIn: 'root' })
export class CustomerService {
  private readonly base = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  getCustomer(): Observable<Customer> {
    return this.http
      .get<ApiResponse<Customer>>(`${this.base}/customer`)
      .pipe(
        map(res => {
          if (res.success && res.data) return res.data;
          throw new Error(res.error ?? 'Failed to load customer.');
        }),
        catchError(this.handleError)
      );
  }

  updateCustomer(customer: Customer): Observable<Customer> {
    return this.http
      .post<ApiResponse<Customer>>(`${this.base}/customer`, customer)
      .pipe(
        map(res => {
          if (res.success && res.data) return res.data;
          throw new Error(res.error ?? 'Failed to save customer.');
        }),
        catchError(this.handleError)
      );
  }

  getOptions(): Observable<OptionsResponse> {
    return this.http
      .get<OptionsResponse>(`${this.base}/options`)
      .pipe(catchError(this.handleError));
  }

  private handleError(err: HttpErrorResponse | Error): Observable<never> {
    if (err instanceof HttpErrorResponse) {
      const body = err.error;
      const msgs: string[] = body?.messages ?? [];
      const detail = msgs.length
        ? msgs.join(' ')
        : body?.error ?? `HTTP ${err.status}: ${err.statusText}`;
      return throwError(() => new Error(detail));
    }
    return throwError(() => err);
  }
}
