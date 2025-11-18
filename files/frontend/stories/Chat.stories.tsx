import type { Meta, StoryObj } from '@storybook/react';
import Chat from '../components/Chat';

const meta: Meta<typeof Chat> = {
  component: Chat,
  title: 'Report/Chat',
};
export default meta;

export const Default: StoryObj<typeof Chat> = {
  args: {},
};