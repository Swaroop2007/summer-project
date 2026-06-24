import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  ReactiveFormsModule,
  FormBuilder,
  FormGroup,
  Validators,
  AbstractControl,
} from '@angular/forms';
import { CustomerService } from '../../services/customer.service';
import { Customer, CustomerDepartment, CustomerStatus } from '../../models/customer.model';
import { NotificationComponent, NotificationType } from '../notification/notification.component';

@Component({
  selector: 'app-customer-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, NotificationComponent],
  templateUrl: './customer-form.component.html',
  styleUrls: ['./customer-form.component.css'],
})
export class CustomerFormComponent implements OnInit {
  form!: FormGroup;
  originalData: Customer | null = null;

  statuses: CustomerStatus[] = ['Active', 'Inactive', 'Pending'];
  departments: CustomerDepartment[] = ['IT', 'HR', 'Finance', 'Operations'];

  loading = false;
  saving = false;
  notificationType: NotificationType = null;
  notificationMessage = '';

  constructor(private fb: FormBuilder, private svc: CustomerService) {}

  ngOnInit(): void {
    this.form = this.fb.group({
      id: [null],
      name: ['', [Validators.required, Validators.maxLength(100)]],
      email: ['', [Validators.required, Validators.email, Validators.maxLength(150)]],
      status: ['', Validators.required],
      department: ['', Validators.required],
    });
    this.loadCustomer();
  }

  loadCustomer(): void {
    this.loading = true;
    this.clearNotification();
    this.svc.getCustomer().subscribe({
      next: (c) => {
        this.originalData = { ...c };
        this.form.patchValue(c);
        this.loading = false;
      },
      error: (err: Error) => {
        this.loading = false;
        this.showNotification('error', err.message);
      },
    });
  }

  onSave(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      this.showNotification('error', 'Please fix the form errors before saving.');
      return;
    }
    this.saving = true;
    this.clearNotification();
    this.svc.updateCustomer(this.form.value as Customer).subscribe({
      next: (updated) => {
        this.originalData = { ...updated };
        this.form.patchValue(updated);
        this.form.markAsPristine();
        this.saving = false;
        this.showNotification('success', 'Customer information saved successfully.');
      },
      error: (err: Error) => {
        this.saving = false;
        this.showNotification('error', err.message);
      },
    });
  }

  onCancel(): void {
    if (this.originalData) {
      this.form.patchValue(this.originalData);
      this.form.markAsPristine();
      this.showNotification('info', 'Changes discarded — original values restored.');
    }
  }

  fieldError(field: string): string {
    const ctrl: AbstractControl = this.form.get(field)!;
    if (!ctrl.touched || ctrl.valid) return '';
    if (ctrl.hasError('required')) return `${this.fieldLabel(field)} is required.`;
    if (ctrl.hasError('email')) return 'Enter a valid email address.';
    if (ctrl.hasError('maxlength')) {
      const max = ctrl.getError('maxlength').requiredLength;
      return `${this.fieldLabel(field)} must be ${max} characters or fewer.`;
    }
    return 'Invalid value.';
  }

  private fieldLabel(f: string): string {
    return { name: 'Name', email: 'Email', status: 'Status', department: 'Department' }[f] ?? f;
  }

  private showNotification(type: NotificationType, msg: string): void {
    this.notificationType = type;
    this.notificationMessage = msg;
    if (type !== 'error') {
      setTimeout(() => this.clearNotification(), 4000);
    }
  }

  private clearNotification(): void {
    this.notificationType = null;
    this.notificationMessage = '';
  }

  get isDirty(): boolean { return this.form.dirty; }
  get isLoading(): boolean { return this.loading; }
  get isSaving(): boolean { return this.saving; }
}
