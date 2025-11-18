import type { Meta, StoryObj } from '@storybook/react';
import ResearchViewer from '../components/ResearchViewer';

const meta: Meta<typeof ResearchViewer> = {
  component: ResearchViewer,
  title: 'Report/ResearchViewer',
};
export default meta;

export const Default: StoryObj<typeof ResearchViewer> = {
  args: {},
};