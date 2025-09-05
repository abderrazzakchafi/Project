import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  Pressable,
  ScrollView,
  SafeAreaView,
  StatusBar,
  Alert,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { format } from 'date-fns';
import AsyncStorage from '@react-native-async-storage/async-storage';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Habit {
  id: string;
  name: string;
  description?: string;
  color: string;
  icon: string;
  frequency: string;
  category?: string;
  completed_today: boolean;
  entry_id?: string;
}

interface DashboardData {
  habits: Habit[];
  stats: {
    total_habits: number;
    completed_today: number;
    completion_percentage: number;
  };
  date: string;
}

export default function Index() {
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [darkMode, setDarkMode] = useState(false);

  // Load theme preference
  useEffect(() => {
    loadThemePreference();
  }, []);

  // Load dashboard data on component mount
  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadThemePreference = async () => {
    try {
      const savedTheme = await AsyncStorage.getItem('theme');
      if (savedTheme === 'dark') {
        setDarkMode(true);
      }
    } catch (error) {
      console.error('Error loading theme preference:', error);
    }
  };

  const toggleTheme = async () => {
    const newTheme = !darkMode;
    setDarkMode(newTheme);
    try {
      await AsyncStorage.setItem('theme', newTheme ? 'dark' : 'light');
    } catch (error) {
      console.error('Error saving theme preference:', error);
    }
  };

  const loadDashboardData = async () => {
    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/dashboard`);
      if (response.ok) {
        const data = await response.json();
        setDashboardData(data);
      } else {
        Alert.alert('Error', 'Failed to load habits');
      }
    } catch (error) {
      console.error('Error loading dashboard data:', error);
      Alert.alert('Error', 'Failed to connect to server');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const toggleHabitCompletion = async (habit: Habit) => {
    try {
      const response = await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/habit-entries`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          habit_id: habit.id,
          date: format(new Date(), 'yyyy-MM-dd'),
          completed: !habit.completed_today,
        }),
      });

      if (response.ok) {
        // Refresh dashboard data
        loadDashboardData();
      } else {
        Alert.alert('Error', 'Failed to update habit');
      }
    } catch (error) {
      console.error('Error toggling habit:', error);
      Alert.alert('Error', 'Failed to connect to server');
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadDashboardData();
  };

  const createSampleHabits = async () => {
    const sampleHabits = [
      { name: 'Drink 8 glasses of water', color: '#3b82f6', icon: 'water', category: 'Health' },
      { name: 'Exercise for 30 minutes', color: '#ef4444', icon: 'fitness', category: 'Health' },
      { name: 'Read for 20 minutes', color: '#10b981', icon: 'book', category: 'Learning' },
      { name: 'Meditate', color: '#8b5cf6', icon: 'leaf', category: 'Wellness' },
      { name: 'Write journal', color: '#f59e0b', icon: 'create', category: 'Personal' },
    ];

    try {
      for (const habit of sampleHabits) {
        await fetch(`${EXPO_PUBLIC_BACKEND_URL}/api/habits`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(habit),
        });
      }
      loadDashboardData();
      Alert.alert('Success', 'Sample habits created!');
    } catch (error) {
      console.error('Error creating sample habits:', error);
      Alert.alert('Error', 'Failed to create sample habits');
    }
  };

  const theme = darkMode ? darkTheme : lightTheme;

  if (loading) {
    return (
      <SafeAreaView style={[styles.container, { backgroundColor: theme.background }]}>
        <StatusBar barStyle={darkMode ? 'light-content' : 'dark-content'} />
        <View style={styles.loadingContainer}>
          <Text style={[styles.loadingText, { color: theme.text }]}>Loading...</Text>
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: theme.background }]}>
      <StatusBar barStyle={darkMode ? 'light-content' : 'dark-content'} />
      
      {/* Header */}
      <View style={[styles.header, { backgroundColor: theme.surface }]}>
        <View>
          <Text style={[styles.title, { color: theme.text }]}>Habit Tracker</Text>
          <Text style={[styles.subtitle, { color: theme.textSecondary }]}>
            {format(new Date(), 'EEEE, MMMM do')}
          </Text>
        </View>
        <Pressable 
          onPress={toggleTheme} 
          style={styles.themeButton}
          accessible
          accessibilityRole="button"
          accessibilityLabel={darkMode ? "Switch to light mode" : "Switch to dark mode"}
        >
          <Ionicons 
            name={darkMode ? 'sunny' : 'moon'} 
            size={24} 
            color={theme.primary} 
          />
        </Pressable>
      </View>

      {/* Stats Card */}
      {dashboardData && (
        <View style={[styles.statsCard, { backgroundColor: theme.surface }]}>
          <View style={styles.statItem}>
            <Text style={[styles.statNumber, { color: theme.primary }]}>
              {dashboardData.stats.completed_today}
            </Text>
            <Text style={[styles.statLabel, { color: theme.textSecondary }]}>Completed</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={[styles.statNumber, { color: theme.primary }]}>
              {dashboardData.stats.total_habits}
            </Text>
            <Text style={[styles.statLabel, { color: theme.textSecondary }]}>Total</Text>
          </View>
          <View style={styles.statDivider} />
          <View style={styles.statItem}>
            <Text style={[styles.statNumber, { color: theme.primary }]}>
              {dashboardData.stats.completion_percentage}%
            </Text>
            <Text style={[styles.statLabel, { color: theme.textSecondary }]}>Rate</Text>
          </View>
        </View>
      )}

      <ScrollView
        style={styles.scrollView}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {dashboardData && dashboardData.habits.length > 0 ? (
          <View style={styles.habitsContainer}>
            <Text style={[styles.sectionTitle, { color: theme.text }]}>Today's Habits</Text>
            {dashboardData.habits.map((habit) => (
              <Pressable
                key={habit.id}
                style={({ pressed }) => [
                  styles.habitCard,
                  { backgroundColor: theme.surface },
                  habit.completed_today && { borderLeftColor: habit.color, borderLeftWidth: 4 },
                  pressed && { opacity: 0.7 }
                ]}
                onPress={() => toggleHabitCompletion(habit)}
                accessible
                accessibilityRole="button"
                accessibilityLabel={`${habit.name}, ${habit.completed_today ? 'completed' : 'not completed'}, tap to toggle`}
              >
                <View style={styles.habitLeft}>
                  <View style={[styles.iconContainer, { backgroundColor: habit.color + '20' }]}>
                    <Ionicons name={habit.icon as any} size={24} color={habit.color} />
                  </View>
                  <View style={styles.habitInfo}>
                    <Text style={[styles.habitName, { color: theme.text }]}>{habit.name}</Text>
                    {habit.category && (
                      <Text style={[styles.habitCategory, { color: theme.textSecondary }]}>
                        {habit.category}
                      </Text>
                    )}
                  </View>
                </View>
                <View style={[
                  styles.checkbox,
                  { 
                    backgroundColor: habit.completed_today ? habit.color : 'transparent',
                    borderColor: habit.completed_today ? habit.color : theme.border
                  }
                ]}>
                  {habit.completed_today && (
                    <Ionicons name="checkmark" size={20} color="white" />
                  )}
                </View>
              </Pressable>
            ))}
          </View>
        ) : (
          <View style={styles.emptyState}>
            <Ionicons name="add-circle-outline" size={64} color={theme.textSecondary} />
            <Text style={[styles.emptyTitle, { color: theme.text }]}>No Habits Yet</Text>
            <Text style={[styles.emptySubtitle, { color: theme.textSecondary }]}>
              Create your first habit to get started
            </Text>
            <Pressable
              style={({ pressed }) => [
                styles.createButton,
                { backgroundColor: theme.primary },
                pressed && { opacity: 0.8 }
              ]}
              onPress={createSampleHabits}
              accessible
              accessibilityRole="button"
              accessibilityLabel="Create sample habits to get started"
            >
              <Text style={styles.createButtonText}>Create Sample Habits</Text>
            </Pressable>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const lightTheme = {
  background: '#f8fafc',
  surface: '#ffffff',
  primary: '#6366f1',
  text: '#1e293b',
  textSecondary: '#64748b',
  border: '#e2e8f0',
};

const darkTheme = {
  background: '#0f172a',
  surface: '#1e293b',
  primary: '#818cf8',
  text: '#f1f5f9',
  textSecondary: '#94a3b8',
  border: '#334155',
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    fontSize: 16,
    fontWeight: '500',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 24,
    paddingVertical: 20,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
  },
  subtitle: {
    fontSize: 16,
    marginTop: 4,
  },
  themeButton: {
    padding: 8,
    borderRadius: 20,
  },
  statsCard: {
    flexDirection: 'row',
    marginHorizontal: 24,
    marginTop: 16,
    paddingVertical: 20,
    paddingHorizontal: 16,
    borderRadius: 16,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  statItem: {
    flex: 1,
    alignItems: 'center',
  },
  statNumber: {
    fontSize: 24,
    fontWeight: 'bold',
  },
  statLabel: {
    fontSize: 14,
    marginTop: 4,
  },
  statDivider: {
    width: 1,
    backgroundColor: '#e2e8f0',
    marginHorizontal: 16,
  },
  scrollView: {
    flex: 1,
  },
  habitsContainer: {
    padding: 24,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    marginBottom: 16,
  },
  habitCard: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 16,
    marginBottom: 12,
    borderRadius: 12,
    elevation: 1,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
  },
  habitLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  habitInfo: {
    flex: 1,
  },
  habitName: {
    fontSize: 16,
    fontWeight: '500',
  },
  habitCategory: {
    fontSize: 14,
    marginTop: 2,
  },
  checkbox: {
    width: 32,
    height: 32,
    borderRadius: 16,
    borderWidth: 2,
    alignItems: 'center',
    justifyContent: 'center',
  },
  emptyState: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 40,
    paddingVertical: 60,
  },
  emptyTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    marginTop: 16,
    textAlign: 'center',
  },
  emptySubtitle: {
    fontSize: 16,
    textAlign: 'center',
    marginTop: 8,
    lineHeight: 24,
  },
  createButton: {
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
    marginTop: 20,
  },
  createButtonText: {
    color: '#ffffff',
    fontSize: 16,
    fontWeight: '600',
  },
});