import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

export type NotificationType = 'success' | 'error' | 'info' | null;

@Component({
  selector: 'app-notification',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div *ngIf="type && message" class="notification" [ngClass]="type" role="alert">
      <span class="icon">{{ icon }}</span>
      <span class="msg">{{ message }}</span>
    </div>
  `,
  styles: [`
    .notification {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 12px 18px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 500;
      margin-bottom: 20px;
      animation: slideIn 0.25s ease;
    }
    @keyframes slideIn {
      from { opacity: 0; transform: translateY(-6px); }
      to   { opacity: 1; transform: translateY(0); }
    }
    .success { background: #ecfdf5; color: #065f46; border: 1px solid #6ee7b7; }
    .error   { background: #fef2f2; color: #991b1b; border: 1px solid #fca5a5; }
    .info    { background: #eff6ff; color: #1e40af; border: 1px solid #93c5fd; }
    .icon    { font-size: 16px; }
  `]
})
export class NotificationComponent {
  @Input() type: NotificationType = null;
  @Input() message = '';

  get icon(): string {
    return this.type === 'success' ? '✓' : this.type === 'error' ? '✕' : 'ℹ';
  }
}
