import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { userAPI } from '../services/api';
import {
  Trophy,
  Medal,
  Award,
  Crown,
  Star,
  TrendingUp
} from 'lucide-react';

const Leaderboard = () => {
  const [leaderboard, setLeaderboard] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [timeframe, setTimeframe] = useState('all');

  useEffect(() => {
    fetchLeaderboard();
  }, [timeframe]);

  const fetchLeaderboard = async () => {
    try {
      setIsLoading(true);
      const response = await userAPI.getLeaderboard(20);
      setLeaderboard(response.data);
    } catch (error) {
      console.error('Error fetching leaderboard:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getRankIcon = (rank) => {
    switch (rank) {
      case 1:
        return <Crown className="w-6 h-6 text-yellow-500" />;
      case 2:
        return <Medal className="w-6 h-6 text-gray-400" />;
      case 3:
        return <Award className="w-6 h-6 text-amber-600" />;
      default:
        return <span className="w-6 h-6 flex items-center justify-center text-lg font-bold text-gray-600">#{rank}</span>;
    }
  };

  const getRankBg = (rank) => {
    switch (rank) {
      case 1:
        return 'bg-gradient-to-r from-yellow-50 to-yellow-100 border-yellow-200';
      case 2:
        return 'bg-gradient-to-r from-gray-50 to-gray-100 border-gray-200';
      case 3:
        return 'bg-gradient-to-r from-amber-50 to-orange-100 border-amber-200';
      default:
        return 'bg-white';
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center mb-8"
      >
        <div className="flex items-center justify-center mb-4">
          <Trophy className="w-8 h-8 text-yellow-500 mr-3" />
          <h1 className="text-3xl font-bold text-gray-900">Leaderboard</h1>
        </div>
        <p className="text-gray-600">
          See how you rank against other German learners worldwide
        </p>
      </motion.div>

      {/* Timeframe Selector */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="flex justify-center mb-8"
      >
        <div className="bg-white rounded-lg shadow-md p-1">
          {[
            { key: 'all', label: 'All Time' },
            { key: 'month', label: 'This Month' },
            { key: 'week', label: 'This Week' }
          ].map((period) => (
            <button
              key={period.key}
              onClick={() => setTimeframe(period.key)}
              className={`px-4 py-2 rounded-md text-sm font-medium transition duration-200 ${
                timeframe === period.key
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {period.label}
            </button>
          ))}
        </div>
      </motion.div>

      {/* Top 3 Podium */}
      {leaderboard.length >= 3 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mb-8"
        >
          <h2 className="text-xl font-bold text-gray-900 text-center mb-6">Top Performers</h2>
          <div className="grid grid-cols-3 gap-4 max-w-3xl mx-auto">
            {/* 2nd Place */}
            <div className="order-1">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
                className={`card text-center p-6 ${getRankBg(2)}`}
              >
                <div className="mb-4">
                  {getRankIcon(2)}
                </div>
                <div className="w-16 h-16 mx-auto mb-3 bg-gradient-to-r from-gray-400 to-gray-500 rounded-full flex items-center justify-center">
                  {leaderboard[1].avatar_url ? (
                    <img
                      src={leaderboard[1].avatar_url}
                      alt={leaderboard[1].username}
                      className="w-full h-full rounded-full object-cover"
                    />
                  ) : (
                    <span className="text-2xl font-bold text-white">
                      {leaderboard[1].username.charAt(0).toUpperCase()}
                    </span>
                  )}
                </div>
                <h3 className="font-bold text-gray-900">{leaderboard[1].username}</h3>
                <p className="text-sm text-gray-600 mb-2">Level {leaderboard[1].level}</p>
                <p className="text-lg font-bold text-gray-900">{leaderboard[1].xp} XP</p>
              </motion.div>
            </div>

            {/* 1st Place */}
            <div className="order-2">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
                className={`card text-center p-6 ${getRankBg(1)} transform scale-110`}
              >
                <div className="mb-4">
                  {getRankIcon(1)}
                </div>
                <div className="w-20 h-20 mx-auto mb-3 bg-gradient-to-r from-yellow-400 to-yellow-600 rounded-full flex items-center justify-center">
                  {leaderboard[0].avatar_url ? (
                    <img
                      src={leaderboard[0].avatar_url}
                      alt={leaderboard[0].username}
                      className="w-full h-full rounded-full object-cover"
                    />
                  ) : (
                    <span className="text-3xl font-bold text-white">
                      {leaderboard[0].username.charAt(0).toUpperCase()}
                    </span>
                  )}
                </div>
                <h3 className="font-bold text-gray-900">{leaderboard[0].username}</h3>
                <p className="text-sm text-gray-600 mb-2">Level {leaderboard[0].level}</p>
                <p className="text-xl font-bold text-gray-900">{leaderboard[0].xp} XP</p>
              </motion.div>
            </div>

            {/* 3rd Place */}
            <div className="order-3">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
                className={`card text-center p-6 ${getRankBg(3)}`}
              >
                <div className="mb-4">
                  {getRankIcon(3)}
                </div>
                <div className="w-16 h-16 mx-auto mb-3 bg-gradient-to-r from-amber-400 to-orange-500 rounded-full flex items-center justify-center">
                  {leaderboard[2].avatar_url ? (
                    <img
                      src={leaderboard[2].avatar_url}
                      alt={leaderboard[2].username}
                      className="w-full h-full rounded-full object-cover"
                    />
                  ) : (
                    <span className="text-2xl font-bold text-white">
                      {leaderboard[2].username.charAt(0).toUpperCase()}
                    </span>
                  )}
                </div>
                <h3 className="font-bold text-gray-900">{leaderboard[2].username}</h3>
                <p className="text-sm text-gray-600 mb-2">Level {leaderboard[2].level}</p>
                <p className="text-lg font-bold text-gray-900">{leaderboard[2].xp} XP</p>
              </motion.div>
            </div>
          </div>
        </motion.div>
      )}

      {/* Full Leaderboard */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6 }}
        className="card"
      >
        <h2 className="text-xl font-bold text-gray-900 mb-6">Full Rankings</h2>

        {leaderboard.length === 0 ? (
          <div className="text-center py-8">
            <Trophy className="w-12 h-12 mx-auto mb-4 text-gray-400" />
            <p className="text-gray-600">No rankings available yet</p>
          </div>
        ) : (
          <div className="space-y-3">
            {leaderboard.map((user, index) => (
              <motion.div
                key={user.username}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.7 + index * 0.05 }}
                className={`flex items-center space-x-4 p-4 rounded-lg border ${
                  index < 3 ? getRankBg(index + 1) : 'bg-white hover:bg-gray-50'
                } transition duration-200`}
              >
                <div className="flex-shrink-0">
                  {getRankIcon(index + 1)}
                </div>

                <div className="flex-shrink-0">
                  <div className="w-12 h-12 bg-gradient-to-r from-primary-500 to-purple-500 rounded-full flex items-center justify-center">
                    {user.avatar_url ? (
                      <img
                        src={user.avatar_url}
                        alt={user.username}
                        className="w-full h-full rounded-full object-cover"
                      />
                    ) : (
                      <span className="text-lg font-bold text-white">
                        {user.username.charAt(0).toUpperCase()}
                      </span>
                    )}
                  </div>
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2">
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {user.username}
                    </p>
                    <span className={`level-badge level-${user.level?.toLowerCase()}`}>
                      {user.level}
                    </span>
                  </div>
                  <div className="flex items-center space-x-4 mt-1">
                    <div className="flex items-center space-x-1">
                      <Star className="w-4 h-4 text-yellow-500" />
                      <span className="text-sm text-gray-600">{user.xp} XP</span>
                    </div>
                  </div>
                </div>

                {index < 3 && (
                  <div className="flex-shrink-0">
                    <div className="flex space-x-1">
                      {[...Array(3 - index)].map((_, i) => (
                        <Star key={i} className="w-4 h-4 text-yellow-500 fill-current" />
                      ))}
                    </div>
                  </div>
                )}
              </motion.div>
            ))}
          </div>
        )}
      </motion.div>

      {/* Stats Summary */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.8 }}
        className="mt-8 grid grid-cols-1 md:grid-cols-3 gap-6"
      >
        <div className="card text-center">
          <TrendingUp className="w-8 h-8 mx-auto mb-2 text-green-600" />
          <div className="text-2xl font-bold text-gray-900">
            {leaderboard.reduce((sum, user) => sum + user.xp, 0)}
          </div>
          <div className="text-sm text-gray-600">Total XP Earned</div>
        </div>
        <div className="card text-center">
          <Trophy className="w-8 h-8 mx-auto mb-2 text-blue-600" />
          <div className="text-2xl font-bold text-gray-900">{leaderboard.length}</div>
          <div className="text-sm text-gray-600">Active Learners</div>
        </div>
        <div className="card text-center">
          <Award className="w-8 h-8 mx-auto mb-2 text-purple-600" />
          <div className="text-2xl font-bold text-gray-900">
            {Math.max(...leaderboard.map(user => user.xp))}
          </div>
          <div className="text-sm text-gray-600">Highest Score</div>
        </div>
      </motion.div>
    </div>
  );
};

export default Leaderboard;